import hashlib, hmac, unittest, threading, uuid
from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPConnection
from mwmp.server import API
from http.server import ThreadingHTTPServer
from mwmp.ledger import Ledger, PaymentError, SYSTEM_FEES

class LedgerTests(unittest.TestCase):
 def setUp(self):
  self.l=Ledger(); self.secret=self.l.create_account("agent-a","agent",1000); self.l.create_account("pub-a","publisher"); self.l.create_resource("guide","pub-a",100,"paid guide")
 def test_payment_is_balanced_and_idempotent(self):
  a=self.l.execute("agent-a","guide","one"); b=self.l.execute("agent-a","guide","one")
  self.assertEqual(a,b); self.assertEqual(self.l.balance("agent-a"),899); self.assertEqual(self.l.balance("pub-a"),100); self.assertEqual(self.l.balance(SYSTEM_FEES),1)
 def test_idempotency_conflict_and_insufficient_funds(self):
  self.l.execute("agent-a","guide","same")
  self.l.create_resource("other","pub-a",10,"other")
  with self.assertRaises(PaymentError) as c: self.l.execute("agent-a","other","same")
  self.assertEqual(c.exception.code,"idempotency_conflict")
  self.l.create_resource("expensive","pub-a",1000,"x")
  with self.assertRaises(PaymentError) as c: self.l.execute("agent-a","expensive","new")
  self.assertEqual(c.exception.code,"insufficient_funds")
 def test_receipt_and_replay_protection(self):
  p=self.l.execute("agent-a","guide","r")
  self.assertEqual(self.l.content("guide","agent-a",p.receipt),"paid guide")
  with self.assertRaises(PaymentError): self.l.content("guide","agent-a","bad")
  nonce="n"; body=b'{"resource_id":"guide"}'; sig=hmac.new(self.secret.encode(),b"POST\n/v1/payments\nn\n"+body,hashlib.sha256).hexdigest()
  self.l.verify_request("agent-a",nonce,sig,"POST","/v1/payments",body)
  with self.assertRaises(PaymentError) as c: self.l.verify_request("agent-a",nonce,sig,"POST","/v1/payments",body)
  self.assertEqual(c.exception.code,"replay_detected")
 def test_concurrent_spend_cannot_overdraw(self):
  self.l.create_resource("costly","pub-a",600,"x")
  def pay(key):
   try: return self.l.execute("agent-a","costly",key).status
   except PaymentError as error: return error.code
  with ThreadPoolExecutor(max_workers=2) as pool: outcomes=list(pool.map(pay,["a","b"]))
  self.assertEqual(outcomes.count("COMPLETED"),1)
  self.assertEqual(outcomes.count("insufficient_funds"),1)
  self.assertGreaterEqual(self.l.balance("agent-a"),0)

class ApiTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.ledger=Ledger(); cls.secret=cls.ledger.create_account("agent-http","agent",1000); cls.ledger.create_account("pub-http","publisher"); cls.ledger.create_resource("http-guide","pub-http",100,"content")
  API.ledger=cls.ledger; cls.server=ThreadingHTTPServer(("127.0.0.1",0),API); cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True); cls.thread.start()
 @classmethod
 def tearDownClass(cls): cls.server.shutdown(); cls.server.server_close()
 def request(self, method,path,body=b"",headers=None):
  c=HTTPConnection("127.0.0.1",self.server.server_port); c.request(method,path,body,headers or {}); r=c.getresponse(); result=r.read(); c.close(); return r.status,result
 def signed(self, method,path,body=b""):
  nonce=str(uuid.uuid4()); sig=hmac.new(self.secret.encode(),f"{method}\n{path}\n{nonce}\n".encode()+body,hashlib.sha256).hexdigest()
  return {"X-Agent-Id":"agent-http","X-Nonce":nonce,"X-Signature":sig}
 def test_402_payment_then_receipt_access(self):
  status,_=self.request("GET","/v1/resources/http-guide")
  self.assertEqual(status,402)
  body=b'{"resource_id":"http-guide"}'; headers=self.signed("POST","/v1/payments",body) | {"Content-Type":"application/json","Idempotency-Key":"http-one"}
  status,result=self.request("POST","/v1/payments",body,headers); self.assertEqual(status,201); receipt=__import__("json").loads(result)["receipt"]
  status,result=self.request("GET","/v1/resources/http-guide",headers=self.signed("GET","/v1/resources/http-guide") | {"X-Payment-Receipt":receipt})
  self.assertEqual(status,200); self.assertEqual(__import__("json").loads(result)["content"],"content")
if __name__ == "__main__": unittest.main()
