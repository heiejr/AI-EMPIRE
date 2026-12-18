"""Twilio voice-call adapter. Calls are never sent without an approved owner action."""
import os
import re
import requests
from .providers import load_env
load_env()
class TwilioVoice:
    def __init__(self):
        self.sid=os.getenv("TWILIO_ACCOUNT_SID","")
        self.token=os.getenv("TWILIO_AUTH_TOKEN","")
        self.from_number=os.getenv("TWILIO_FROM_NUMBER","")
    def configured(self):
        return bool(self.sid and self.token and self.from_number)
    def place_call(self,to_number,message):
        if not self.configured(): raise RuntimeError("Configure TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN and TWILIO_FROM_NUMBER first.")
        if not re.fullmatch(r"\+[1-9]\d{7,14}",str(to_number)): raise ValueError("Destination must use E.164 format, e.g. +27123456789.")
        if not message.strip(): raise ValueError("Call message cannot be empty.")
        twiml="<Response><Say>"+self._xml(message)+"</Say></Response>"
        url=f"https://api.twilio.com/2010-04-01/Accounts/{self.sid}/Calls.json"
        response=requests.post(url,auth=(self.sid,self.token),data={"To":to_number,"From":self.from_number,"Twiml":twiml},timeout=25)
        response.raise_for_status()
        data=response.json()
        return {"call_sid":data.get("sid"),"status":data.get("status"),"to":to_number}
    @staticmethod
    def _xml(value):
        return str(value).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;").replace('"',"&quot;").replace("'","&apos;")
