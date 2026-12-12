# Portable fictional reserve simulation; no GUI or game dependencies.
NAMES=['Prepared meals','Medicine','Components','Steel','Wood','Chemfuel']
DEFAULTS=[30,15,20,200,200,0]
START=[58,9,27,340,250,18]

class ReserveModel:
    def __init__(self):
        self.stock=START.copy(); self.targets=DEFAULTS.copy(); self.muted=[False]*6
        self.hour=0; self.history=[[n] for n in START]; self.alerts=True
    def advance(self):
        self.hour+=1
        for i,used in enumerate([2,1,0,3,4,0]):
            self.stock[i]=max(0,self.stock[i]-used)
            self.history[i]=(self.history[i]+[self.stock[i]])[-48:]
    def deliver(self,index,amount):
        self.stock[index]=min(100000,self.stock[index]+max(0,int(amount)))
    def low(self,index): return self.targets[index]>0 and self.stock[index]<self.targets[index]
    def snapshot(self):
        return dict(schema=1,stock=self.stock,targets=self.targets,muted=self.muted,hour=self.hour,history=self.history,alerts=self.alerts)
    @classmethod
    def restore(cls,data):
        if not isinstance(data,dict) or data.get('schema')!=1: raise ValueError('Unsupported snapshot format')
        for key in ['stock','targets']:
            values=data.get(key)
            if not isinstance(values,list) or len(values)!=6 or any(type(n)!=int or not 0<=n<=100000 for n in values): raise ValueError('Invalid '+key)
        if type(data.get('hour'))!=int or not 0<=data['hour']<=1000000: raise ValueError('Invalid hour')
        if not isinstance(data.get('muted'),list) or len(data['muted'])!=6 or any(type(n)!=bool for n in data['muted']): raise ValueError('Invalid alert settings')
        if type(data.get('alerts'))!=bool: raise ValueError('Invalid map alert setting')
        histories=data.get('history')
        if not isinstance(histories,list) or len(histories)!=6: raise ValueError('Invalid history')
        if any(not isinstance(h,list) or not 1<=len(h)<=48 or any(type(n)!=int or not 0<=n<=100000 for n in h) for h in histories): raise ValueError('Invalid history samples')
        m=cls(); m.stock=data['stock'].copy(); m.targets=data['targets'].copy(); m.muted=data['muted'].copy(); m.hour=data['hour']; m.history=[h.copy() for h in histories]; m.alerts=data['alerts']; return m
