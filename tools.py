"""Validated tools exposed to the KTS support agent."""
import csv, json
from datetime import datetime
from pathlib import Path
from rag import PolicySearch

# AI-assisted (ChatGPT), reviewed against the assessment schemas and data.
def _tool(name, description, properties, required):
    return {"type":"function","function":{"name":name,"description":description,"parameters":{"type":"object","properties":properties,"required":required}}}
S=lambda desc:{"type":"string","description":desc}
I=lambda desc:{"type":"integer","description":desc}
TOOLS=[
 _tool("get_order","Look up one order: items, amount, status and how late it was.",{"order_id":S("Order id such as KTS1004")},["order_id"]),
 _tool("check_pincode","Check whether KTS delivers to a six-digit pincode and its fee.",{"pincode":S("Six digit delivery pincode")},["pincode"]),
 _tool("search_policy","Search KTS policy documents for an answer.",{"query":S("Question to search in policy documents")},["query"]),
 _tool("calculate_refund","Calculate an eligible refund; this does not issue payment.",{"order_id":S("Order id"),"reason":{"type":"string","description":"Reason for refund","enum":["late","quality","wrong_item"]}},["order_id","reason"]),
 _tool("issue_refund","Issue a previously calculated and permitted refund.",{"order_id":S("Order id"),"amount":I("Exact integer amount quoted by calculate_refund")},["order_id","amount"]),
 _tool("escalate_to_human","Send a case to a human supervisor.",{"order_id":S("Order id"),"summary":S("Reason for escalation")},["order_id","summary"]),
]
class Toolbox:
 def __init__(self,data_dir="data",docs_dir="docs"):
  self.orders=self._read(Path(data_dir)/"orders.csv","order_id")
  self.zones=self._read(Path(data_dir)/"zones.csv","pincode")
  self.search=PolicySearch(docs_dir); self.refunds=[]; self.escalations=[]
 @staticmethod
 def _read(path,key):
  with path.open(newline="",encoding="utf-8") as f: return {r[key]:r for r in csv.DictReader(f)}
 def get_order(self,order_id):
  oid=str(order_id).strip().upper(); row=self.orders.get(oid)
  if not row:return {"error":f"order {oid} not found"}
  delivered=row.get("delivered_time") or None; late=None
  if delivered:
   fmt="%H:%M"; promised=datetime.strptime(row['promised_time'],fmt); actual=datetime.strptime(delivered,fmt)
   late=int((actual-promised).total_seconds()/60)
  return {"order_id":oid,"customer_id":row['customer_id'],"items":row['items'],"payment":row['payment'],"status":row['status'],"promised_time":row['promised_time'],"amount":int(row['amount']),"delivered_time":delivered,"late_minutes":late}
 def check_pincode(self,pincode):
  pin=str(pincode).strip()
  if not pin.isdigit() or len(pin)!=6:return {"error":"pincode must have 6 digits"}
  row=self.zones.get(pin)
  if not row:return {"pincode":pin,"area":None,"serviceable":False,"delivery_fee":None}
  serviceable=row.get('serviceable','').strip().lower() in ('yes','true','1')
  return {"pincode":pin,"area":row.get('area') or None,"serviceable":serviceable,"delivery_fee":int(row['delivery_fee']) if serviceable else None}
 def search_policy(self,query): return {"query":query,"results":self.search.search(query,k=3)}
 def calculate_refund(self,order_id,reason):
  oid=str(order_id).strip().upper(); order=self.get_order(oid)
  if 'error' in order:return order
  if order['status']!='Delivered':return {"error":f"order {oid} is {order['status']}; only delivered orders can be refunded"}
  if reason=='late': pct=50 if order['late_minutes']>=60 else 25 if order['late_minutes']>=30 else 0
  elif reason=='quality':pct=50
  elif reason=='wrong_item':pct=100
  else:return {"error":"reason must be one of: late, quality, wrong_item"}
  refund=(order['amount']*pct+50)//100
  return {"order_id":oid,"reason":reason,"percent":pct,"refund":refund,"needs_approval":refund>300}
 def issue_refund(self,order_id,amount):
  oid=str(order_id).strip().upper(); order=self.get_order(oid)
  if 'error' in order:return order
  if any(r['order_id']==oid for r in self.refunds):return {"error":f"order {oid} already refunded"}
  item={"order_id":oid,"amount":amount,"refund_id":"RF-"+oid}; self.refunds.append(item); return dict(item)
 def escalate_to_human(self,order_id,summary):
  item={"ticket":f"ESC-{len(self.escalations)+1:03d}","order_id":str(order_id).strip().upper(),"summary":summary,"message":"A supervisor will call you within 2 hours."}
  self.escalations.append(item); return {"ticket":item['ticket'],"message":item['message']}
 def call(self,name,arguments):
  byname={x['function']['name']:x['function'] for x in TOOLS}
  if name not in byname:return {"error":f"unknown tool: {name}"}
  if isinstance(arguments,str):
   try: arguments=json.loads(arguments)
   except (ValueError,TypeError):return {"error":"arguments are not valid JSON"}
  if not isinstance(arguments,dict):return {"error":"arguments are not valid JSON"}
  schema=byname[name]['parameters']; props=schema['properties']
  for arg in schema['required']:
   if arg not in arguments:return {"error":f"missing argument: {arg}"}
  for arg,value in arguments.items():
   if arg not in props:return {"error":f"unexpected argument: {arg}"}
   typ=props[arg]['type']; valid=(isinstance(value,str) if typ=='string' else isinstance(value,int) and not isinstance(value,bool))
   if not valid:return {"error":f"argument {arg} must be {typ}"}
   if 'enum' in props[arg] and value not in props[arg]['enum']:return {"error":"reason must be one of: late, quality, wrong_item"}
  try:return getattr(self,name)(**arguments)
  except Exception as exc:return {"error":f"tool failed: {type(exc).__name__}"}
