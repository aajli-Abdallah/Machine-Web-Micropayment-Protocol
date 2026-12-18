"""Minimal standard-library HTTP API for the local MVP."""
from __future__ import annotations
import argparse, json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from .ledger import Ledger, PaymentError, MICRO_USD

class API(BaseHTTPRequestHandler):
    ledger: Ledger
    def log_message(self, *_): pass
    def reply(self, status, body, headers=None):
        encoded=json.dumps(body).encode(); self.send_response(status)
        self.send_header("Content-Type","application/json"); self.send_header("Content-Length",str(len(encoded)))
        for k,v in (headers or {}).items(): self.send_header(k,str(v))
        self.end_headers(); self.wfile.write(encoded)
    def data(self):
        return self.rfile.read(int(self.headers.get("Content-Length",0)))
    def auth(self, body):
        agent=self.headers.get("X-Agent-Id","")
        self.ledger.verify_request(agent,self.headers.get("X-Nonce",""),self.headers.get("X-Signature",""),self.command,self.path,body)
        return agent
    def do_GET(self):
        try:
            if self.path.startswith("/v1/resources/"):
                rid=self.path.rsplit("/",1)[-1]; receipt=self.headers.get("X-Payment-Receipt")
                if receipt:
                    agent=self.auth(b""); self.reply(200,{"resource_id":rid,"content":self.ledger.content(rid,agent,receipt)}); return
                q=self.ledger.quote(rid); self.reply(402,{"error":"payment_required","payment":q},{"Payment-Required":"true","Cache-Control":"no-store"}); return
            self.reply(404,{"error":"not_found"})
        except PaymentError as e: self.reply(e.status,{"error":e.code,"message":str(e)})
    def do_POST(self):
        raw=self.data()
        try:
            data=json.loads(raw or b"{}")
            if self.path=="/v1/accounts":
                secret=self.ledger.create_account(data["id"],data["kind"],int(data.get("opening_balance",0))); self.reply(201,{"id":data["id"],"secret":secret,"unit":"micro-usd"}); return
            if self.path=="/v1/resources":
                self.ledger.create_resource(data["id"],data["publisher_id"],int(data["price"]),data["body"]); self.reply(201,{"id":data["id"]}); return
            if self.path=="/v1/payments":
                agent=self.auth(raw); p=self.ledger.execute(agent,data["resource_id"],self.headers.get("Idempotency-Key", "")); self.reply(201,{"id":p.id,"status":p.status,"receipt":p.receipt,"amount":p.amount,"fee":p.fee,"currency":"USD","unit":"micro-usd"}); return
            self.reply(404,{"error":"not_found"})
        except PaymentError as e: self.reply(e.status,{"error":e.code,"message":str(e)})
        except (KeyError, ValueError, json.JSONDecodeError) as e: self.reply(400,{"error":"invalid_request","message":str(e)})

def main():
    p=argparse.ArgumentParser(); p.add_argument("--database",default="mwmp.db"); p.add_argument("--port",type=int,default=8080); a=p.parse_args()
    API.ledger=Ledger(a.database); ThreadingHTTPServer(("127.0.0.1",a.port),API).serve_forever()
if __name__ == "__main__": main()
