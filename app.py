from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import random
import threading
import time
import urllib.request

PROC_ID = int(os.environ["PROC_ID"])          # 0, 1, 2...
PROC_NAME = os.environ["PROC_NAME"]      # Ex.: P1, P2, P3
N_PROCS = int(os.environ["N_PROCS"])        # Ex.: 3
PEERS = [p.strip() for p in os.environ["PEERS"].split(",") if p.strip()]

lock = threading.Lock()
lamport = 0
vector = [0] * N_PROCS
msg_seq = 0


def log_event(event_type, msg_info, vec_before, vec_after):
    print(
        f"[{PROC_NAME}] tipo={event_type:<11} | msg={msg_info:<14} | "
        f"L={lamport:<2} | V_antes={vec_before} -> V_depois={vec_after}",
        flush=True,
    )


def local_or_send_step(event_type, msg_info="-"):
    global lamport
    with lock:
        vec_before = vector.copy()
        lamport += 1
        vector[PROC_ID] += 1
        vec_after = vector.copy()
        snap_l = lamport
        snap_v = vec_after.copy()
        log_event(event_type, msg_info, vec_before, vec_after)
    return snap_l, snap_v


def receive_step(msg_id, remote_l, remote_v):
    global lamport
    with lock:
        vec_before = vector.copy()
        lamport = max(lamport, remote_l) + 1
        for k in range(N_PROCS):
            vector[k] = max(vector[k], remote_v[k])
        vector[PROC_ID] += 1
        vec_after = vector.copy()
        log_event("RECEBIMENTO", msg_id, vec_before, vec_after)


def send_message(target_url, payload):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"{target_url}/msg",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=3):
            pass
    except Exception as exc:
        print(f"[{PROC_NAME}] falha ao enviar {payload['msg_id']}: {exc}", flush=True)


def activity_loop():
    global msg_seq
    # Pequena pausa inicial para todos os contêineres subirem
    time.sleep(2 + PROC_ID * 0.5)
    while True:
        time.sleep(random.uniform(1.5, 4.0))
        if random.random() < 0.45 or not PEERS:
            local_or_send_step("INTERNO", "-")
        else:
            with lock:
                msg_seq += 1
                msg_id = f"{PROC_NAME}#m{msg_seq}"
            l_val, v_val = local_or_send_step("ENVIO", msg_id)
            target = random.choice(PEERS)
            payload = {
                "msg_id": msg_id,
                "from": PROC_NAME,
                "lamport": l_val,
                "vector": v_val,
            }
            threading.Thread(target=send_message, args=(target, payload), daemon=True).start()


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/msg":
            self.send_response(404)
            self.end_headers()
            return

        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length).decode("utf-8"))

        # Atraso aleatório para evidenciar concorrência na rede
        time.sleep(random.uniform(0.1, 1.2))
        receive_step(body["msg_id"], body["lamport"], body["vector"])

        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"ok")

    def log_message(self, format, *args):
        # Silencia o log padrão do BaseHTTPRequestHandler para manter a saída limpa
        return


if __name__ == "__main__":
    threading.Thread(target=activity_loop, daemon=True).start()
    server = ThreadingHTTPServer(("0.0.0.0", 8000), Handler)
    print(f"[{PROC_NAME}] iniciado (id={PROC_ID}, peers={PEERS})", flush=True)
    server.serve_forever()