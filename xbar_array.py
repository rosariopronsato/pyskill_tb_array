from bit_cell import BIT_CELL

class xBAR_ARRAY(BIT_CELL):
    '''
    # Sizing and technology
    ## Sizing
    _N_row          # number of rows
    _N_col          # number of columns
    _device         # techology of the bitcell
    _Rparast
    _Cparast

    #KPIs
    _Eprog          # Programming energy
    _Eread          # Read enrgy
    _Ir              # Current ratio of 1 bitcell
                    # Parallel write capacity
    '''
    def __init__(self, R=2, C=2, dev = BIT_CELL(), Rp = 0, Cp = 0):
        # Sizing and technology
        self._N_row = R
        self._N_col = C
        self._device = dev
        self._Rparast = Rp
        self._Cparast = Cp

        #KPIs
        self._Eprog = -1
        self._Eread = -1
        self._Ir = -1


   # Getters and Setters
    @property
    def N_row(self):
        return self._N_row

    @N_row.setter
    def N_row(self, value):
        self._N_row = value

    @property
    def N_col(self):
        return self._N_col

    @N_col.setter
    def N_col(self, value):
        self._N_col = value

    @property
    def device(self):
        return self._device

    @device.setter
    def device(self, value):
        self._device = value

    @property
    def Rparast(self):
        return self._Rparast

    @Rparast.setter
    def Rparast(self, value):
        self._Rparast = value

    @property
    def Cparast(self):
        return self._Cparast

    @Cparast.setter
    def Cparast(self, value):
        self._Cparast = value                

        
    def arraySize(self):
        bitcell_size = self._device.cellSize()
        array_size = bitcell_size * self.N_row * self.N_row
        return array_size
    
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
    pass



