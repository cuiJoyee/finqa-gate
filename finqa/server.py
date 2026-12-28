"""Local HTTP service, always bound to loopback by default."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json, argparse
from .reference import answer

class MockServer(ThreadingHTTPServer):
    daemon_threads=True
    def __init__(self, address, corpus, variant):
        super().__init__(address, Handler); self.corpus=corpus; self.variant=variant

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass
    def send_json(self,status,payload):
        body=json.dumps(payload,ensure_ascii=False).encode("utf-8")
        self.send_response(status); self.send_header("Content-Type","application/json; charset=utf-8")
        self.send_header("Content-Length",str(len(body)));self.end_headers();self.wfile.write(body)
    def do_GET(self):
        self.send_json(200,{"service":"finqa-demo","variant":self.server.variant}) if self.path=="/health" else self.send_json(404,{"error":"NOT_FOUND"})
    def do_POST(self):
        if self.path!="/ask": return self.send_json(404,{"error":"NOT_FOUND"})
        try:
            count=int(self.headers.get("Content-Length","0"))
            if count<=0 or count>65536:
                return self.send_json(400,{"error":"INVALID_LENGTH"})
            body=json.loads(self.rfile.read(count))
            if not isinstance(body,dict) or not {"id","kind","params"}<=set(body) or not isinstance(body.get("params"),dict):
                return self.send_json(400,{"error":"INVALID_REQUEST"})
            result=answer(body,self.server.corpus,self.server.variant)
        except (ValueError,KeyError,TypeError,ArithmeticError):
            return self.send_json(422,{"error":"INVALID_INPUT"})
        return self.send_json(200,result)
