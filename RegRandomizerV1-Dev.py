import winreg, ctypes, sys
import tkinter.messagebox as msg
import random
import tkinter
def reqAdmin():
    try:
        result = ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, " ".join(sys.argv), None, 1)
        return result > 32
    except Exception as e:
        print("Error:", e)
        return False
def isAdmin():
    try:return ctypes.windll.shell32.IsUserAnAdmin()
    except:return False
def walk_keys(root, path=""):
    try:
        with winreg.OpenKey(root, path, 0, winreg.KEY_READ) as key:
            index = 0
            while True:
                try: name = winreg.EnumKey(key, index)
                except OSError: break
                index += 1
                child = f"{path}\\{name}" if path else name
                yield child
                yield from walk_keys(root, child)
    except OSError: pass
def randomByteGenerator():
    randomByte = random.randint(0, 255)
    return hex(randomByte)
def randomByteForVal(value):
    length = len(value)
    byteSequence = ""
    for i in range(length): byteSequence += randomByteGenerator().lstrip("0x")
    byteSequence = byteSequence.strip() 
    binSeq = bytes.fromhex(byteSequence)
    return binSeq
def generateRandomCharacter():
    charactersToGenerate = r"abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ~`1!2@3#4$5%6^7&8*9(0)-_=+[]{}\;'<>?,./"
    return charactersToGenerate[random.randint(0, len(charactersToGenerate)-1)]
def getRandomizedDataForRegKey(keyData):
    length = len(keyData)
    string = ""
    for i in range(length): string += generateRandomCharacter()
    return string
EXCLUSION_LIST = []
ALL_MAINKEYS_MAP_OG = {winreg.HKEY_LOCAL_MACHINE: ["SOFTWARE", "SYSTEM"], winreg.HKEY_CURRENT_USER: ["AppEvents", "Console", "Control Panel", "Environment", "EUDC", "Keyboard Layout", "Network", "Printers", "SOFTWARE", "System", "Volatile Environment"]}
#ALL_MAINKEYS_MAP = {winreg.HKEY_LOCAL_MACHINE: ["SOFTWARE", "SYSTEM"], winreg.HKEY_CURRENT_USER: ["AppEvents", "Console", "Control Panel", "Environment", "EUDC", "Keyboard Layout", "Network", "Printers", "SOFTWARE", "System", "Volatile Environment"]}
REV_VAL_MAP = dict(zip(["HKLM", "HKCU"], list(ALL_MAINKEYS_MAP_OG.values())))
REV_KEY_MAP = dict(zip(["HKLM", "HKCU"], list(ALL_MAINKEYS_MAP_OG.keys())))
FRWD_KEY_MAP = dict(zip(list(ALL_MAINKEYS_MAP_OG.keys()), ["HKLM", "HKCU"]))

class MainProgram:
    def __init__(self):
        self.tkWindow = tkinter.Tk()
        self.tkWindow.title("Registry Randomizer v1")
        infoLbl = tkinter.Label(self.tkWindow, text="Welcome to RegRandomizer v1")
        infoLbl.grid(row=0, column=0)
        self.regKeys = tkinter.LabelFrame(self.tkWindow, text="Registry Keys to Include")
        self.regKeys.grid(row=0, column=0)
        self.tree = TreeCheckbox(self.regKeys, REV_VAL_MAP)
        self.RSideFrame = tkinter.Frame(self.tkWindow)
        self.RSideFrame.grid(row=0, column=1)
        regTypes=  tkinter.LabelFrame(self.RSideFrame, text="Registry Types")
        regTypes.grid(row=0, column=0)
        self.regDwordVar = tkinter.IntVar()
        self.regSzVar = tkinter.IntVar()
        self.regBinaryVar = tkinter.IntVar()
        self.cbDword = tkinter.Checkbutton(regTypes, text="REG_DWORD", variable=self.regDwordVar, onvalue=1, offvalue=0)
        self.cbDword.grid(row=0, column=0, sticky="W")
        self.cbSz = tkinter.Checkbutton(regTypes, text="REG_SZ", variable=self.regSzVar, onvalue=1, offvalue=0)
        self.cbSz.grid(row=1, column=0, sticky="W")
        self.cbBinary = tkinter.Checkbutton(regTypes, text="REG_BINARY", variable=self.regBinaryVar, onvalue=1, offvalue=0)
        self.cbBinary.grid(row=2, column=0, sticky="W")
        #tkinter.Checkbutton(regTypes)
        self.counter = tkinter.LabelFrame(self.RSideFrame, text="Counts")
        self.counter.grid(row=1, column=0)
        self.COUNTS=  {"HKLM": [0,0,0], "HKCU": [0,0,0]}
        self.counterLabel = tkinter.Label(self.counter, text="INITIALIZING")
        self.counterLabel.grid(row=0, column=0)
        self.TARGET_KEYS = dict(ALL_MAINKEYS_MAP_OG)
        self.updateCounter()
        self.startButton = tkinter.Button(self.RSideFrame, text="Start The Randomizing", command=self.startAction)
        self.startButton.grid(row=2, column=0)
        self.tkWindow.mainloop()
    def payloadBegin(self):
        # BINARY, DWORD, SZ ALL SUCCESS
        #COUNT_HKCU = [] # BINARY[SUCC, FAIL], DWORD[SUCC, FAIL], SZ[SUCC, FAIL]
        for mainKey, mapKey in list(self.TARGET_KEYS.items()):
            for subMapKey in mapKey:
                for subkey in walk_keys(mainKey, subMapKey):
                    try:
                        with winreg.OpenKey(mainKey, subkey, 0, winreg.KEY_ALL_ACCESS) as key:
                            n_sub, n_val, _ = winreg.QueryInfoKey(key)
                            for i in range(n_val):
                                name, data, vtype = winreg.EnumValue(key, i)
                                InExclusionList = False 
                                for excl in EXCLUSION_LIST: 
                                    if (str(subkey)+"\\"+str(name)).find(excl) != -1: InExclusionList = True
                                try:
                                    if InExclusionList: continue
                                    IDX = None
                                    if vtype == winreg.REG_BINARY and self.regBinaryVar.get() == 1: winreg.SetValueEx(key, name, 0, vtype, randomByteForVal(data)); IDX = 0
                                    elif vtype == winreg.REG_DWORD and self.regDwordVar.get() == 1: winreg.SetValueEx(key, name, 0, vtype, ((int(str(data))+1)*random.randint(0,5))-1); IDX = 1
                                    elif vtype == winreg.REG_SZ and self.regSzVar.get() == 1: winreg.SetValueEx(key, name, 0, vtype, getRandomizedDataForRegKey(data)); IDX = 2
                                    self.COUNTS[FRWD_KEY_MAP[mainKey]][IDX] += 1
                                    self.updateCounter()
                                except Exception as EXP: print(f"NOT DONE: {subMapKey} - \\{subkey}\\{name}", EXP)
                                else: print(f"DONE: {subMapKey} - \\{subkey}\\{name}")
                    except OSError: pass
        self.tree.unlock()
        self.cbDword.configure(state="normal"); self.cbBinary.configure(state="normal"); self.cbSz.configure(state="normal")
    def updateCounter(self):
        string = ""
        #idxLs = ["REG_BINARY", "REG_DWORD", "REG_SZ"]
        for k, v in self.COUNTS.items():
            string += f"{k}:  REG_BINARY: {v[0]}\n\tREG_DWORD: {v[1]}\n\tREG_SZ: {v[2]}\n"
        self.counterLabel.configure(text=string)
    def startAction(self):
        act = msg.askyesno("Know what you're doing???", "If you don't know what this is, press NO. Only run this in a VM. Dev is not responsible for damages", icon="warning")
        if act == False: return
        self.cbDword.configure(state="disabled"); self.cbBinary.configure(state="disabled"); self.cbSz.configure(state="disabled")
        targetKeys = self.tree.summarizeSelections()
        newKeyDict = {}
        for k, v in targetKeys.items():
            newKeyDict[REV_KEY_MAP[k]] = v
        self.TARGET_KEYS = newKeyDict
        self.payloadBegin()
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
    
def main():
    if not isAdmin():
        if not reqAdmin(): return
    else: MainProgram()
main()