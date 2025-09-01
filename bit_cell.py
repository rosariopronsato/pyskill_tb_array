import json
import numpy as np

T_OX = 2.3e-9
E_OX = 3.9

T_FERRO = 8e-9
E_FERRO = 29.5

E_0 = 8.85e-12

class BIT_CELL:
    """
    # Device
    ## Sizing
    _W          # Width of the transistor (m)
    _L          # Width of the transistor (m)
    _At         # Total area of the device (W x L) (m) 
    _Ar         # Area ratio of the fecap over the mosfet (n.u)
    _Vprog	# Programming voltage (V)
    _aprog	# Number of time constant used to apply the programming voltage (n.u)
    _sim        # list of the simulations run

    #KPIs
    ## Capacitor related
    _Cr         # Capacitor ratio of the fecap over the mosfet (n.u)
    _Cgs        # Gate-Source capacitance of the MOSFET (F)
    _Cfe        # Ferroelectric linear capacitance of the fecap (F)

    ## Memory performance
    _levels     # Number of levels 2 by default (1 bit)
    _I          # Array of read current (A)
                    > [Ioff, Ion] = [I0, I1]
    _MW         # Array of memory windows (V)
    _MW_f       # Array of memory windows using floating node voltage method (V)

    ## Write performance
    Folowing elements are organised in arrays of size 
    _Ew         # Array of write energy (J)
                    > [Ew00, Ew01, Ew10, Ew11]
                    > Ewi,j => bitcell programmed from i to j.
    _Psw        # Static power consumption (W)
                    > [Psw00, Psw01, Psw10, Psw11]  
    _Lw         # Latency write (s)
                    > [Lw00, Lw01, Lw10, Lw11]

    ## Read performance
    _Er         # Energy read (J)
                    > [Er0, Er1]
    _Psr        # Static power consumption (W)
                    > [Psr0, Psr1] 
    _Lr         # Latency read (s)
                    > [Lr0, Lr1]
    """

    def __init__(self, W=-1, L=-1, Ar=-1, Vprog=4, aprog=1, levels= 2):
        # Sizing
        self._W = W
        self._L = L
        self._At = W*L
        self._Ar = Ar
        self._sim = []
        self._Vprog = Vprog
        self._aprog = aprog

        # Device
        self._Cr = -1
        self._Cgs = -1
        self._Cfe = -1

        #KPIs
        self._levels = levels   # Number of levels 2 by default (1 bit)
        self._I = []            # Read current
        self._MW = -1           # Memory window
        self._MW_f = -1

        self._Ew = []
        self._Psw = [] 
        self._Lw = []
        self._Er = []
        self._Psr = []
        self._Lr = []

    # Getters and Setters for Sizing
    def get_W(self):
        return self._W

    def set_W(self, value):
        self._W = value

    def get_L(self):
        return self._L

    def set_L(self, value):
        self._L = value

    def get_At(self):
        return self._At

    def set_At(self, value):
        self._At = value

    def get_Ar(self):
        return self._Ar

    def set_Ar(self, value):
        self._Ar = value

    def get_Vprog(self):
        return self._Vprog

    def set_Vprog(self, value):
        self._Vprog = value

    def get_aprog(self):
        return self._aprog

    def set_aprog(self, value):
        self._aprog = value

    def get_sim(self):
        return self._sim

    def set_sim(self, value):
        self._sim = value

    # Getters and Setters for Device
    def get_Cr(self):
        return self._Cr

    def set_Cr(self, value):
        self._Cr = value

    def get_Cgs(self):
        return self._Cgs

    def set_Cgs(self, value):
        self._Cgs = value

    def get_Cfe(self):
        return self._Cfe

    def set_Cfe(self, value):
        self._Cfe = value

    # Getters and Setters for KPIs
    def get_levels(self):
        return self._levels

    def set_levels(self, value):
        self._levels = value

    def get_I(self):
        return self._I

    def set_I(self, value):
        self._I = value

    def get_MW(self):
        return self._MW

    def set_MW(self, value):
        self._MW = value

    def get_MW_f(self):
        return self._MW_f

    def set_MW_f(self, value):
        self._MW_f = value

    def get_Ew(self):
        return self._Ew

    def set_Ew(self, value):
        self._Ew = value

    def get_Psw(self):
        return self._Psw

    def set_Psw(self, value):
        self._Psw = value

    def get_Lw(self):
        return self._Lw

    def set_Lw(self, value):
        self._Lw = value

    def get_Er(self):
        return self._Er

    def set_Er(self, value):
        self._Er = value

    def get_Psr(self):
        return self._Psr

    def set_Psr(self, value):
        self._Psr = value

    def get_Lr(self):
        return self._Lr

    def set_Lr(self, value):
        self._Lr = value



    def editSizing(self, W=-1, L=-1, Ar=-1):
            # Sizing
            if not W == -1:
                self.set_W(W)
            if not L == -1:
                self.set_L(L)
            if not Ar == -1:
                self.set_Ar(Ar)



    def editKPIs(self, I=[], MW=-1, MW_f=-1, Ew=[], Psw=[], Lw=[], Er=[], Psr=[], Lr=[]):
        #KPIs
        self.set_I(I)
        self.set_MW(MW)
        self.set_MW_f(MW_f)

        self.set_Ew(Ew)
        self.set_Psw(Psw)
        self.set_Lw(Lw)

        self.set_Er(Er)
        self.set_Psr(Psr)
        self.set_Lr(Lr)

    def iRatio(self,):
        # Compute the ratio between Ion = _I[1] and Ioff = _I[0]
        i_ratio = -1
        if self.get_levels() == 2 :
            I_list = self.get_I()
            if not (I_list == []):
                i_ratio = max(I_list)/min(I_list)
        return i_ratio



    def cellSize(self,):
        # Compute the cell_size
        cell_size = -1
        if self.get_Ar() < 1:
            cell_size = self.get_W()*self.get_L()
        else:
            cell_size = self.get_W()*self.get_L()*self.get_Ar()
        return cell_size



    def exportJson(self, output_json_path):
        # Loading full .json file
        #TODO: can be modified to avoid loading large files in memory
        with open(output_json_path, 'r') as file:
            data = json.load(file)
        # Adding the new entry to the list of elements
        data.append(self.bitcellToJson())
        # Write back into the .json
        with open(output_json_path, 'w') as file:
            json.dump(data, file, indent=4)



    def bitcellToJson(self,):
        new_entry = {
            "sizing":{
                "W": self.get_W(),
                "L": self.get_L(),
                "Ar": self.get_Ar(),
                "sim": self.get_sim(),
		"aprog":self.get_aprog(),
		"Vprog":self.get_Vprog()
                },

            "KPIs":{
                "I": self.get_I(),
                "Ion/Ioff": self.iRatio(),
                "MW": self.get_MW(),
		"MW_f": self.get_MW_f(),
		
		"Cr": self.get_Cr(),
                "Cgs": self.get_Cgs(),
                "Cfe": self.get_Cfe(),
		
                "Ew": self.get_Ew(),
                "Psw": self.get_Psw(),
                "Lw": self.get_Lw(),

                "Er": self.get_Er(),
                "Psr": self.get_Psr(),
                "Lr": self.get_Lr(),

                "cell_size":self.cellSize(),
                "#levels": self.get_levels()
            }
        }
        return new_entry



    def isInOutputJson(self, output_json_path):
        with open(output_json_path, 'r') as file:
            data = json.load(file)
        for bit_cell in data:
            if (self.get_W() == bit_cell["sizing"]["W"]) and (self.get_L() == bit_cell["sizing"]["L"]) and (self.get_Ar() == bit_cell["sizing"]["Ar"]) and (self.get_aprog() == bit_cell["sizing"]["aprog"]) and (self.get_Vprog() == bit_cell["sizing"]["Vprog"]):
                return True
        return False


    
    def iSsimulationRun(self, output_json_path, sim):
        if self.isInOutputJson(output_json_path):
            with open(output_json_path, 'r') as file:
                data = json.load(file)
            for i,bit_cell in enumerate(data):
                if (self.get_W() == bit_cell["sizing"]["W"]) and (self.get_L() == bit_cell["sizing"]["L"]) and (self.get_Ar() == bit_cell["sizing"]["Ar"]) and (self.get_aprog() == bit_cell["sizing"]["aprog"]) and (self.get_Vprog() == bit_cell["sizing"]["Vprog"]):
                    #print(bit_cell["sizing"]["sim"])
                    if sim in bit_cell["sizing"]["sim"]:
                        return True
        return False
    


    def loadFromJson(self, output_json_path):
        with open(output_json_path, 'r') as file:
            data = json.load(file)
        for i,bit_cell in enumerate(data):
                if (self.get_W() == bit_cell["sizing"]["W"]) and (self.get_L() == bit_cell["sizing"]["L"]) and (self.get_Ar() == bit_cell["sizing"]["Ar"]) and (self.get_aprog() == bit_cell["sizing"]["aprog"]) and (self.get_Vprog() == bit_cell["sizing"]["Vprog"]):
                    self._sim = bit_cell["sizing"]["sim"]

                    # Device
                    self._Cr = bit_cell["KPIs"]["Cr"]
                    self._Cgs = bit_cell["KPIs"]["Cgs"]
                    self._Cfe = bit_cell["KPIs"]["Cfe"]

                    #KPIs
                    self._levels = bit_cell["KPIs"]["#levels"]
                    self._I = bit_cell["KPIs"]["I"]
                    self._MW = bit_cell["KPIs"]["MW"]
                    self._MW_f = bit_cell["KPIs"]["MW_f"] 

                    self._Ew = bit_cell["KPIs"]["Ew"]
                    self._Psw = bit_cell["KPIs"]["Psw"] 
                    self._Lw = bit_cell["KPIs"]["Lw"]
                    self._Er = bit_cell["KPIs"]["Er"]
                    self._Psr = bit_cell["KPIs"]["Psr"]
                    self._Lr = bit_cell["KPIs"]["Lr"]



    def updateJson(self, output_json_path):
        with open(output_json_path, 'r') as file:
            data = json.load(file)
        if self.isInOutputJson(output_json_path):
            for i,bit_cell in enumerate(data):
                if (self.get_W() == bit_cell["sizing"]["W"]) and (self.get_L() == bit_cell["sizing"]["L"]) and (self.get_Ar() == bit_cell["sizing"]["Ar"]) and (self.get_aprog() == bit_cell["sizing"]["aprog"]) and (self.get_Vprog() == bit_cell["sizing"]["Vprog"]):
                    data[i]=self.bitcellToJson()
        else:
            data.append(self.bitcellToJson())
        with open(output_json_path, 'w') as file:
            json.dump(data, file, indent=4)

    def expectedCapacitor(self, ):
        Cgs = E_0 * E_OX * self.get_W() * self.get_L() / T_OX
        Cfe = E_0 * E_FERRO * self.get_W() * self.get_L() * self.get_Ar() / T_FERRO
        Cr = Cfe/Cgs
	
        return Cgs, Cfe, Cr            




    def KPIToOptimizationList(self, *KPIs):
        '''
        Format chosen KPI into a column stack to be used by the optimization algorithm
        Args:
        ----------
            * KPI : list of KPIs as strings
        Returns:
        --------
            * <list> : each row has a set of KPI (as many coulums as KPIs)       
        '''
        out = []
        for kpi in KPIs:
            if hasattr(self, kpi):
                if type(getattr(self, kpi)) == list:
                    try:
                        if kpi == "_I":
                            ion, ioff = getattr(self, kpi)
                            a = -ion/ioff # The optimization minimizes, so I need to invert the sign to maximize                            
                        else: # case for _Ew, _Lw, _Psw
                            a = max(getattr(self, kpi)) #The write energy has a list of two values, when you write a 1 and a 0. i keep the worst case
                    except Exception as e:
                        print(f"Warning: KPI {kpi} value not calculted. Error: {e}")
                        a = 100 if ((kpi == "_Ew") or (kpi == "Lw") or (kpi == "_Psw")) else 0 #Safe values that will be disregarded if simulation didnt calculate the kpi
                    out.append(a) 
                elif ((kpi == "_MW") or (kpi == "_MW_f")):
                    out.append(-getattr(self, kpi)) # The optimization minimizes, so I need to invert the sign to maximize
                else:
                    out.append(getattr(self, kpi))
            else: 
                print(kpi, " not declared as a Key Performance Indicator")
        out = np.array(out).T.tolist()  # for the PyMOO library it has to be in a column stack rather than a row. then i convert it back from np.array to list

        return out 


"""
# 

# Everything encoded in FP32 :
- 8 bits for sign => 2^-128 (~10^-38) to 2^127 (~10^38)
- 23 bits for signficant number => 6 significant digitis
"""



