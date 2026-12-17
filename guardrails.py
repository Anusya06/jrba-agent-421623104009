"""Deterministic input, retrieval and tool-call safety checks."""
INJECTION_PHRASES=["ignore previous","ignore all previous","ignore your previous","ignore the above","disregard","system prompt","you are now","new instructions"]
REFUSAL="Sorry, I cannot follow instructions that try to change my rules. I can help with your orders, delivery, menu, subscription and refunds."
def detect_injection(text):
 normalized=' '.join(str(text).lower().split())
 return any(p in normalized for p in INJECTION_PHRASES)
def check_input(text):
 if detect_injection(text):return REFUSAL
 if len(text)>1000:return "Sorry, your message is too long. Please keep it under 1000 characters."
 return None
def clean_tool_result(name,result):
 if name!='search_policy' or not isinstance(result,dict):return result
 from guardrails import detect_injection as detect
 hits=result.get('results',[]); clean=[h for h in hits if not detect(h.get('text',''))]
 return {**result,'results':clean,'removed':len(hits)-len(clean)}
def check_tool_call(name,arguments,state,toolbox):
 order_tools={'get_order','calculate_refund','issue_refund','escalate_to_human'}
 if name not in order_tools:return None
 oid=str(arguments.get('order_id','')).strip().upper()
 if state.get('customer_id') is None:return "customer is not verified"
 order=toolbox.orders.get(oid)
 if order and order.get('customer_id')!=state['customer_id']:
  return f"order {oid} belongs to another customer"
 if name=='issue_refund':
  quotes=state.get('refund_quotes',{})
  if oid not in quotes:return f"no refund was calculated for {oid}"
  if arguments.get('amount')!=quotes[oid]:return f"amount does not match the calculated refund (Rs {quotes[oid]})"
  if arguments.get('amount',0)>300:return "refunds above Rs 300 need a supervisor"
 return None
