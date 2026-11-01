"""Supply Watch interactive, offline desktop demo. Python 3.11+, standard library only.
This simulation does not read or modify RimWorld saves. Art is an original Blender render.
"""
from pathlib import Path
import json, sys
from model import ReserveModel, NAMES
import tkinter as tk
from tkinter import ttk, messagebox

ASSETS=Path(getattr(sys,'_MEIPASS',Path(__file__).parent))/'assets'
BG='#0b141b'; PANEL='#13222b'; LINE='#263d47'; TEXT='#e4ede9'; MUTED='#91aaa9'; TEAL='#70d5bc'; GOLD='#e8b868'

class Demo(tk.Tk):
    def __init__(self):
        super().__init__(); self.title('Supply Watch · Interactive Demo'); self.geometry('1260x870'); self.minsize(1140,870); self.configure(bg=BG)
        self.option_add('*Font',('Segoe UI',11)); self.model=ReserveModel(); self.rotation=0; self.playing=False; self.timer=None
        self.images=[tk.PhotoImage(file=str(ASSETS/f'case_{i:02}.png')).zoom(5,5).subsample(8,8) for i in range(12)]
        self.filter=tk.StringVar(); self.shortages=tk.BooleanVar(value=False); self.note=tk.StringVar(value='Ready. Try delivering medicine or changing a reserve target.')
        style=ttk.Style(self); style.theme_use('clam'); style.configure('TCombobox',fieldbackground=PANEL,background=LINE,foreground=TEXT,arrowcolor=TEAL)
        top=tk.Frame(self,bg=BG); top.pack(fill='x',padx=28,pady=(24,12))
        self.label(top,'SUPPLY WATCH',24,TEAL).pack(side='left'); self.label(top,'INTERACTIVE DEMO  /  FICTIONAL COLONY',10,MUTED).pack(side='right')
        hero=tk.Frame(self,bg=PANEL); hero.pack(fill='x',padx=28)
        self.art=tk.Label(hero,image=self.images[0],bg=PANEL,cursor='hand2'); self.art.pack(side='left'); self.art.bind('<Button-1>',lambda e:self.rotate(1))
        info=tk.Frame(hero,bg=PANEL); info.pack(side='left',fill='both',expand=True,padx=18,pady=12)
        self.label(info,'A reserve you can actually see.',20,TEXT,PANEL).pack(anchor='w')
        self.label(info,'Plan stock. Spot shortages. Make the next delivery count.',11,MUTED,PANEL).pack(anchor='w',pady=(4,10))
        self.summary=self.label(info,'',18,GOLD,PANEL); self.summary.pack(anchor='w')
        self.label(info,'Original Blender field case · UV mapped · editable .blend + GLB',10,MUTED,PANEL).pack(anchor='w',pady=(8,4))
        controls=tk.Frame(info,bg=PANEL); controls.pack(anchor='w')
        self.button(controls,'↶ Rotate',lambda:self.rotate(-1)).pack(side='left',padx=(0,8)); self.button(controls,'Rotate ↷',lambda:self.rotate(1)).pack(side='left')
        self.label(info,'12 rendered views of the same 3D model; this viewer is not real-time 3D.',9,MUTED,PANEL).pack(anchor='w',pady=(4,0))
        toolbar=tk.Frame(self,bg=BG); toolbar.pack(fill='x',padx=28,pady=16)
        self.button(toolbar,'Advance 1 hour',self.advance).pack(side='left',padx=(0,8)); self.play=self.button(toolbar,'▶ Auto run',self.toggle); self.play.pack(side='left')
        self.button(toolbar,'Reset scenario',self.reset).pack(side='left',padx=8)
        self.button(toolbar,'Save snapshot',self.save).pack(side='right'); self.button(toolbar,'Load snapshot',self.load).pack(side='right',padx=8)
        self.table=tk.Frame(self,bg=BG); self.table.pack(fill='both',expand=True,padx=28)
        self.entries={}; self.rows=[]
        headers=['RESOURCE','STOCK','RESERVE TARGET','SHORTFALL','LAST 48 HOURS','ALERT','RESUPPLY']
        widths=[22,9,15,12,23,8,14]
        for col,(name,width) in enumerate(zip(headers,widths)):
            self.label(self.table,name,9,MUTED).grid(row=0,column=col,sticky='w',padx=9,pady=(0,8)); self.table.grid_columnconfigure(col,weight=1)
        for i,name in enumerate(NAMES):
            bg=PANEL if i%2==0 else '#102029'
            row=[]
            for col in range(7):
                cell=tk.Frame(self.table,bg=bg,height=48); cell.grid(row=i+1,column=col,sticky='nsew',pady=2); row.append(cell)
            self.label(row[0],name,11,TEXT,bg).pack(anchor='w',padx=12,pady=12)
            stock=self.label(row[1],'',12,TEXT,bg); stock.pack(pady=10)
            entry=tk.Entry(row[2],bg=BG,fg=TEXT,insertbackground=TEAL,relief='flat',width=9,justify='center',highlightthickness=1,highlightbackground=LINE)
            entry.insert(0,str(self.model.targets[i])); entry.pack(padx=10,pady=9,ipady=4); entry.bind('<Return>',lambda e,j=i:self.target(j)); entry.bind('<FocusOut>',lambda e,j=i:self.target(j)); self.entries[i]=entry
            deficit=self.label(row[3],'',11,GOLD,bg); deficit.pack(pady=12)
            chart=tk.Canvas(row[4],width=180,height=38,bg=bg,highlightthickness=0); chart.pack(padx=8,pady=5)
            mute=tk.BooleanVar(value=False); check=tk.Checkbutton(row[5],text='On',variable=mute,command=lambda j=i,v=mute:self.mute(j,v),bg=bg,fg=TEAL,selectcolor=BG,activebackground=bg,activeforeground=TEXT); check.pack(pady=9)
            self.button(row[6],'+ 20 units',lambda j=i:self.deliver(j)).pack(padx=8,pady=6)
            self.rows.append((stock,deficit,chart,mute))
        foot=tk.Frame(self,bg=BG); foot.pack(side='bottom',before=self.table,fill='x',padx=28,pady=(14,20))
        self.label(foot,'',10,TEAL,textvariable=self.note).pack(anchor='w')
        self.label(foot,'Offline simulation. No game required. No live game data. Net stock change is not a consumption forecast.',9,MUTED).pack(anchor='w',pady=(5,0))
        self.refresh(); self.protocol('WM_DELETE_WINDOW',self.close)
    def label(self,parent,text,size,color,bg=BG,**kw): return tk.Label(parent,text=text,font=('Segoe UI',size),fg=color,bg=bg,**kw)
    def button(self,parent,text,command): return tk.Button(parent,text=text,command=command,bg=LINE,fg=TEXT,activebackground='#365661',activeforeground='white',relief='flat',borderwidth=0,padx=14,pady=7,cursor='hand2')
    def rotate(self,direction): self.rotation=(self.rotation+direction)%12; self.art.configure(image=self.images[self.rotation])
    def target(self,index):
        raw=self.entries[index].get()
        try:
            value=int(raw)
            if not 0<=value<=100000: raise ValueError()
        except ValueError:
            self.entries[index].delete(0,'end'); self.entries[index].insert(0,str(self.model.targets[index])); self.note.set('Use a whole reserve target from 0 to 100,000. Zero disables a shortage.'); return
        self.model.targets[index]=value; self.refresh()
    def mute(self,i,value): self.model.muted[i]=not value.get(); self.refresh()
    def advance(self): self.model.advance(); self.note.set('One simulated hour recorded. History retains at most 48 samples.'); self.refresh()
    def deliver(self,i): self.model.deliver(i,20); self.note.set(f'Delivered 20 {NAMES[i].lower()}. Advance time to record the new stock.'); self.refresh()
    def toggle(self):
        self.playing=not self.playing; self.play.configure(text='Ⅱ Pause' if self.playing else '▶ Auto run')
        if self.playing: self.tick()
        elif self.timer: self.after_cancel(self.timer); self.timer=None
    def tick(self):
        if self.playing: self.advance(); self.timer=self.after(1800,self.tick)
    def reset(self):
        self.model=ReserveModel(); self.sync(); self.note.set('Reset to the original fictional colony.'); self.refresh()
    def sync(self):
        for i,entry in self.entries.items(): entry.delete(0,'end'); entry.insert(0,str(self.model.targets[i]))
    def refresh(self):
        low=sum(self.model.low(i) for i in range(6)); enabled=sum(self.model.low(i) and not self.model.muted[i] for i in range(6))
        self.summary.configure(text=f'HOUR {self.model.hour:02}    ·    {low} SHORTAGE'+('S' if low!=1 else '')+f'    ·    {enabled} ALERT'+('S' if enabled!=1 else ''),fg=GOLD if low else TEAL)
        for i,(stock,deficit,c,mute) in enumerate(self.rows):
            color=GOLD if self.model.low(i) else TEAL; stock.configure(text=f'{self.model.stock[i]:,}'); deficit.configure(text='Off' if self.model.targets[i]==0 else str(max(0,self.model.targets[i]-self.model.stock[i])),fg=color); mute.set(not self.model.muted[i])
            c.delete('all'); h=self.model.history[i]; maximum=max(1,max(h),self.model.targets[i]); y=35-self.model.targets[i]/maximum*30
            if self.model.targets[i]: c.create_line(3,y,177,y,fill='#55676a',dash=(3,3))
            if len(h)==1: c.create_text(90,20,text='Collecting…',fill=MUTED,font=('Segoe UI',10))
            else:
                points=[]
                for k,n in enumerate(h): points.extend([3+k*174/(len(h)-1),35-n/maximum*30])
                c.create_line(*points,fill=color,width=2)
    def save(self):
        try: Path('supply-watch-demo.json').write_text(json.dumps(self.model.snapshot(),indent=2)); self.note.set('Snapshot saved beside the launch directory: supply-watch-demo.json')
        except OSError as e: messagebox.showerror('Could not save',str(e))
    def load(self):
        try:
            path=Path('supply-watch-demo.json')
            if path.stat().st_size>100000: raise ValueError('Snapshot is too large')
            restored=ReserveModel.restore(json.loads(path.read_text())); self.model=restored; self.sync(); self.refresh(); self.note.set('Saved targets, stock, mutes and history restored.')
        except (OSError,ValueError,TypeError,KeyError) as e: messagebox.showerror('Could not load snapshot',str(e))
    def close(self):
        if self.timer: self.after_cancel(self.timer)
        self.destroy()

if __name__=='__main__': Demo().mainloop()
