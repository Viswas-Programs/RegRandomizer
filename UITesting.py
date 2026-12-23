import tkinter
class TreeCheckbox:
    def __init__(self, master: tkinter.Widget, mapping: dict, mainKeyCmd=None, subKeyCmd=None):
        self.mapping = mapping
        self.master = master
        self.checkButtons: dict[str, dict[str, list]] = {}
        self.mainKeyCmd= mainKeyCmd
        self.subKeyCmd = subKeyCmd
        counter = -1
        self.lockButtons = False
        for key, value in self.mapping.items():
            counter += 1
            var = tkinter.IntVar()
            self.checkButtons[key] = {"MAIN": [var]}
            frame = tkinter.Frame(self.master)
            frame.grid(row=counter, column=0, sticky="W")
            minimizeBtn = tkinter.Button(frame, text="🗕", justify="left", width=0)
            minimizeBtn.configure(command=lambda k=key, l=minimizeBtn: self.minimizeMaximizeEntry(k, l))
            minimizeBtn.grid(row=0, column=0, sticky="W")
            chb = tkinter.Checkbutton(frame, text=key, variable=self.checkButtons[key]["MAIN"][0], onvalue=1, offvalue=0, justify="left")
            chb.configure(command=lambda i=chb: self.mainKeyCommander(i))
            chb.grid(row=0, column=1, sticky="W")
            chb.MAIN_KEY = True
            chb.KEY = key
            chb.MINIMIZED_STATE = False
            self.checkButtons[key]["MAIN"].append(chb)
            for subval in value:
                counter += 1
                var1 = tkinter.IntVar()
                self.checkButtons[key][subval] = [var1]
                subchb = tkinter.Checkbutton(self.master, text=subval, variable=self.checkButtons[key][subval][0], onvalue=1, offvalue=0)
                subchb.configure(command=lambda j=subchb: self.subKeyCommander(j))
                subchb.grid(row=counter, column=0, padx=70, sticky="W")
                subchb.MAIN_KEY = False
                subchb.KEY = key
                subchb.SUBKEY = subval
                self.checkButtons[key][subval].append(subchb)
    def subKeyCommander(self, caller: tkinter.Checkbutton=None):
        if self.lockButtons: caller.toggle(); return
        if self.checkButtons[caller.KEY]["MAIN"][0].get() == 0: self.checkButtons[caller.KEY]["MAIN"][1].select()
    def mainKeyCommander(self, caller: tkinter.Checkbutton):
        if self.lockButtons: caller.toggle(); return
        if self.checkButtons[caller.KEY]["MAIN"][0].get() == 1:
            for v in self.checkButtons[caller.KEY].values(): v[1].select()
        else:
            for v in self.checkButtons[caller.KEY].values(): v[1].deselect()
        return
    def minimizeMaximizeEntry(self, key: str, button: tkinter.Button):
        state = self.checkButtons[key]["MAIN"][1].MINIMIZED_STATE
        if state: button.configure(text="🗕")
        else: button.configure(text="+")
        for k, v in self.checkButtons[key].items():
            if k=="MAIN": continue
            if state: v[1].grid()
            else: v[1].grid_remove()
        self.checkButtons[key]["MAIN"][1].MINIMIZED_STATE = not state

    def summarizeSelections(self):
        constructedDict = {}
        for k, v in self.checkButtons.items():
            if v["MAIN"][0].get() == 0: continue
            itemsToAdd = []
            for btnKey, btnList in v.items(): 
                if btnKey == "MAIN": continue
                if btnList[0].get() == 1: itemsToAdd.append(btnKey)
            constructedDict[k] = itemsToAdd
        self.lock()
        return constructedDict
    def lock(self): self.lockButtons = True
    def unlock(self): self.lockButtons = False
a = tkinter.Tk()
B = TreeCheckbox(a, {"TESTING": ["TEST123", "TEST789"], "TESTBALLS": ["TEST69", "BALLS"]})
def sumrzSel(): print(B.summarizeSelections())
summarizeButton = tkinter.Button(a, text="Summarize", command=sumrzSel)
summarizeButton.grid(row=10, column=0)
a.mainloop()
