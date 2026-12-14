import json
import shlex
from datetime import datetime, timezone

import pytest

from studio import nuvem
from studio.project import StudioError

T0 = datetime(2026, 12, 13, 20, 0, tzinfo=timezone.utc)


@pytest.fixture()
def pasta(tmp_path, monkeypatch):
    monkeypatch.setattr(nuvem, "WORKSPACE", tmp_path)
    monkeypatch.setattr(nuvem, "DIR", tmp_path / ".nuvem")
    monkeypatch.setattr(nuvem, "ESTADO", tmp_path / ".nuvem" / "pod.json")
    monkeypatch.delenv("RUNPOD_API_KEY", raising=False)
    return tmp_path


def test_pod_nasce_com_prazo_ssh_e_sem_reinicio():
    c = nuvem.corpo_pod("NVIDIA GeForce RTX 4090", 90, "img:1", 80, "SECURE", "ssh-ed25519 AAA x", agora=T0)
    assert c["stopAt"] == "2026-12-13T21:30:00Z"
    assert c["gpu"] == {"id": "NVIDIA GeForce RTX 4090", "count": 1}
    assert c["ports"] == ["22/tcp"] and c["env"]["PUBLIC_KEY"] == "ssh-ed25519 AAA x" and c["env"]["VIGIA_MIN"] == "15"
    assert c["restarts"] == {"policy": "NEVER"} and "registry" not in c
    assert nuvem.corpo_pod("g", 30, "i", 50, "COMMUNITY", "k", registro="reg1", agora=T0)["registry"] == "reg1"


@pytest.mark.parametrize("minutos", [5, 601])
def test_prazo_fora_do_limite_e_recusado(minutos):
    with pytest.raises(StudioError):
        nuvem.corpo_pod("g", minutos, "i", 50, "SECURE", "k", agora=T0)


def test_comando_remoto_cita_cada_argumento():
    log, linha = nuvem.comando_remoto(["narrate", "meu projeto; rm -rf /"], quando=T0)
    assert log == "logs/nuvem-20261213-200000.log"
    assert shlex.quote("meu projeto; rm -rf /") in linha
    assert linha.startswith("mkdir -p logs && nohup python -m studio narrate ")
    with pytest.raises(StudioError):
        nuvem.comando_remoto([])
    _, sh = nuvem.comando_remoto(["docker/cloud/vozes/teste.sh", "saida"], quando=T0, script=True)
    assert "nohup bash docker/cloud/vozes/teste.sh saida >" in sh
    for ruim in (["/etc/x.sh"], ["../x.sh"], ["docker/cloud/x.py"]):
        with pytest.raises(StudioError):
            nuvem.comando_remoto(ruim, script=True)


def test_chave_da_api_vem_do_env(pasta):
    with pytest.raises(StudioError):
        nuvem.chave_api()
    (pasta / ".env").write_text('OUTRA=1\nRUNPOD_API_KEY="rpa_teste"\n', encoding="utf-8")
    assert nuvem.chave_api() == "rpa_teste"


def test_desligar_recusa_resultado_nao_trazido(pasta, monkeypatch):
    chamadas = []
    monkeypatch.setattr(nuvem, "_req", lambda m, c, *a, **k: chamadas.append((m, c)))
    nuvem._salvar({"id": "pod1", "ultimo_rodar": "2026-12-13T20:10:00Z", "ultimo_trazer": "2026-12-13T20:05:00Z"})
    with pytest.raises(StudioError, match="trazer"):
        nuvem.desligar()
    assert chamadas == []
    assert nuvem.desligar(forcar=True)["desligado"] == "pod1"
    assert chamadas == [("DELETE", "/pods/pod1")] and not nuvem.ESTADO.exists()


def test_desligar_depois_de_trazer(pasta, monkeypatch):
    monkeypatch.setattr(nuvem, "_req", lambda *a, **k: None)
    nuvem._salvar({"id": "pod2", "ultimo_rodar": "2026-12-13T20:10:00Z", "ultimo_trazer": "2026-12-13T20:40:00Z"})
    assert nuvem.desligar()["desligado"] == "pod2"


def test_gpus_so_nvidia_secure_com_estoque_por_preco(monkeypatch):
    cat = {"gpus": [
        {"id": "NVIDIA GeForce RTX 4090", "manufacturer": "NVIDIA", "secure": True, "availability": "MEDIUM",
         "price": {"secure": 0.89}, "memory": 24, "minVcpuCount": 8, "minRam": 31,
         "dataCenters": [{"id": "EU-RO-1", "availability": "MEDIUM"}, {"id": "X", "availability": "NONE"}]},
        {"id": "NVIDIA RTX A4000", "manufacturer": "NVIDIA", "secure": True, "availability": "LOW",
         "price": {"secure": 0.25}, "memory": 16},
        {"id": "AMD MI300X", "manufacturer": "AMD", "secure": True, "availability": "LOW", "price": {"secure": 2.39}},
        {"id": "NVIDIA B200", "manufacturer": "NVIDIA", "secure": True, "availability": "NONE", "price": {"secure": 9}},
        {"id": "NVIDIA A100 SXM 40", "manufacturer": "NVIDIA", "secure": False, "availability": "LOW",
         "price": {"secure": 0, "community": 1}},
    ]}
    monkeypatch.setattr(nuvem, "_req", lambda *a, **k: cat)
    g = nuvem.gpus()
    assert [x["id"] for x in g] == ["NVIDIA RTX A4000", "NVIDIA GeForce RTX 4090"]
    assert g[1]["usd_hora"] == 0.89 and g[1]["datacenters"] == ["EU-RO-1"]


def test_midia_usada_so_o_que_o_plano_cita(pasta):
    lib = pasta / "library"
    (lib / "music").mkdir(parents=True)
    (lib / "sets-gallery").mkdir()
    (lib / "music" / "crusade.mp3").write_bytes(b"x")
    (lib / "music" / "crusade.mp3.license.json").write_text(
        '{"source": "https://incompetech.com/Crusade.mp3"}', encoding="utf-8")
    (lib / "music" / "nao-usada.mp3").write_bytes(b"y")
    (lib / "sets-gallery" / "galeria.png").write_bytes(b"z")
    plano = pasta / "projects" / "p" / "plan"
    plano.mkdir(parents=True)
    (plano / "edit_plan.json").write_text('{"music": "library/music/crusade.mp3", "x": "library/inexistente.mp3"}',
                                          encoding="utf-8")
    usados = [p.relative_to(pasta).as_posix() for p in nuvem.midia_usada("p")]
    assert usados == ["library/music/crusade.mp3", "library/music/crusade.mp3.license.json"]
    assert nuvem.fonte_publica(lib / "music" / "crusade.mp3") == "https://incompetech.com/Crusade.mp3"
    assert nuvem.fonte_publica(lib / "music" / "nao-usada.mp3") == ""
    assert nuvem.midia_usada("nao-existe") == []


def _tarefa_falsa(monkeypatch, falha_em=""):
    chamadas = []

    def passo(nome, retorno=None):
        def f(*a, **k):
            chamadas.append(nome)
            if nome == falha_em:
                raise StudioError(f"falhou {nome}")
            if nome == "ligar":
                nuvem._salvar({"id": "podX"})
            return retorno
        return f

    monkeypatch.setattr(nuvem, "ligar", passo("ligar", {"status": "RUNNING"}))
    monkeypatch.setattr(nuvem, "enviar", passo("enviar"))
    monkeypatch.setattr(nuvem, "rodar", passo("rodar"))
    monkeypatch.setattr(nuvem, "esperar", passo("esperar", {"terminou": True, "final": "ok [terminou]"}))
    monkeypatch.setattr(nuvem, "trazer", passo("trazer"))
    monkeypatch.setattr(nuvem, "_req", lambda m, c, *a, **k: chamadas.append(f"{m} {c}"))
    return chamadas


@pytest.mark.parametrize("falha_em", ["", "enviar", "rodar", "esperar", "trazer"])
def test_tarefa_sempre_apaga_a_maquina(pasta, monkeypatch, falha_em):
    chamadas = _tarefa_falsa(monkeypatch, falha_em)
    if falha_em in ("enviar", "rodar", "esperar"):
        with pytest.raises(StudioError):
            nuvem.tarefa("p", ["narrate", "p"], "gpu")
    else:
        r = nuvem.tarefa("p", ["narrate", "p"], "gpu")
        assert r.get("trazido") is (None if falha_em == "trazer" else True)
    assert chamadas[-1] == "DELETE /pods/podX"
    assert not nuvem.ESTADO.exists()
    hist = (pasta / ".nuvem" / "historico.jsonl").read_text(encoding="utf-8").strip().splitlines()
    assert len(hist) == 1 and json.loads(hist[0])["projeto"] == "p"


def test_ligar_recusa_segunda_maquina(pasta):
    nuvem._salvar({"id": "pod3"})
    with pytest.raises(StudioError, match="já há"):
        nuvem.ligar("g")
    assert json.loads(nuvem.ESTADO.read_text())["id"] == "pod3"
