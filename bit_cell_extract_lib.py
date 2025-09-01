from bit_cell import BIT_CELL
import numpy as np
from skillbridge import Workspace
from skillbridge import Key
from skillbridge import Symbol
 
from extraction_library import *

TB_0_MW ="/home/rpronsato@inl34.ec-lyon.fr/HCMOS9A_109/simulations/TB_NFeMFET_GO1_0_MW/spectre/schematic/netlist/netlist"
TB_1_READ = "/home/rpronsato@inl34.ec-lyon.fr/HCMOS9A_109/simulations/TB_NFeMFET_GO1_1_read/spectre/schematic/netlist/netlist"
TB_2_WRITE = "/home/rpronsato@inl34.ec-lyon.fr/HCMOS9A_109/simulations/TB_NFeMFET_GO1_2_write/spectre/schematic/netlist/netlist"

# TB_0_MW ="/home/rpronsato@inl34.ec-lyon.fr/HCMOS9A_109/simulations/TB_NFeMFET_GO2_0_MW/spectre/schematic/netlist/netlist"
# TB_1_READ = "/home/rpronsato@inl34.ec-lyon.fr/HCMOS9A_109/simulations/TB_NFeMFET_GO2_1_read/spectre/schematic/netlist/netlist"
# TB_2_WRITE = "/home/rpronsato@inl34.ec-lyon.fr/HCMOS9A_109/simulations/TB_NFeMFET_GO2_2_write/spectre/schematic/netlist/netlist"

#GO1 has the transistor called M0 and GO2 N0. attention


I_THRESHOLD = 100e-9

V_SEARCH_P = 1
V_SEARCH_M = -1

VDS_READ = 250e-3

def extractVth(i_vector, vgs_vector, i_threshold=I_THRESHOLD):
    vth = 0
    if np.sum(i_vector>i_threshold) == 0:
        #Always OFF, maximum value retained
        vth = V_SEARCH_P
    elif np.sum(i_vector>i_threshold) == np.sum(i_vector>0): 
        #Always ON, minimal value retained
        vth = V_SEARCH_M
    else:
        #Otherwise extract first occurence
        index = np.where(np.abs(i_vector - i_threshold) == min(np.abs(i_vector - i_threshold)))[0][0]
        vth = vgs_vector[index]
    return vth
    
def extractWriteKIPFromVector(x_t, y_pferro, y_pwrite_tot, t_start, t_end):
    x_samp, y_pferro_samp  = extractVectorBetween(x_t, y_pferro, t_start, t_end)
    Lw = 0
    if(y_pferro_samp[-1] != y_pferro_samp[0]):
        Lw = extractResponseTime(x_samp, y_pferro_samp)
        
    x_samp, y_pwrite_tran = extractVectorBetween(x_t, y_pwrite_tot, t_start, t_start + Lw) 
    Ew = np.trapz(y_pwrite_tran, x=x_samp)
    
    x_samp, y_pwrite_static = extractVectorBetween(x_t, y_pwrite_tot, t_start + Lw, t_end) 
    Psw = np.mean(y_pwrite_tran)
    
    return Lw, Ew, Psw

def extractMW(workspace, bit_cell=BIT_CELL(), is_first_run=True):
    # Extraction of the memory window

    # Load the netlist
    if is_first_run:
        workspace['design'](TB_0_MW)
    
    workspace['analysis'](Symbol('tran'), Key('stop'), "50u",  Key('errpreset'), "conservative",  Key('binnum'), "")
    workspace['desVar']("vsearchp", V_SEARCH_P)
    workspace['desVar']("vsearchm", V_SEARCH_M)
    workspace['desVar']("vprogp", bit_cell.get_Vprog())
    workspace['desVar']("vprogm", -1 * bit_cell.get_Vprog())
    workspace['desVar']("vds", VDS_READ)
    workspace['desVar']("vc", 1.35)
    workspace['desVar']("ttransi", 100e-9)
    workspace['desVar']( "tfe", 8e-9)
    workspace['desVar']("t0", 0)
    workspace['desVar']("t", 1e-6)
    workspace['desVar']("psat", 0.157)
    workspace['desVar']("await", 1)
    workspace['desVar']("asearch", 10)
    workspace['desVar']("astart", 20)
    workspace['desVar']("aprog", bit_cell.get_aprog())
    workspace['desVar']("W", bit_cell.get_W())
    workspace['desVar']("L", bit_cell.get_L())
    workspace['desVar']("Ar", bit_cell.get_Ar())
    workspace['desVar']("i_threshold", 100e-9)
    workspace['desVar']("sampt", 10e-9)
    workspace['desVar']("vinit", "vprogp")
    workspace['desVar']("t1", "t0+t*astart")
    workspace['desVar']("pr", "psat*0.99")
    workspace['desVar']("afe", "W*L*Ar"	)
    workspace['desVar']("t2", "t1+ttransi")
    workspace['desVar']("t3", "t2+t*aprog")
    workspace['desVar']("t4", "t3+ttransi")
    workspace['desVar']("t5", "t4+t*await")
    workspace['desVar']("t6", "t5+ttransi")
    workspace['desVar']("t7", "t6+t*asearch")
    workspace['desVar']("t8", "t7+ttransi")
    workspace['desVar']("t9", "t8+t*await")
    workspace['desVar']("t10", "t9+ttransi")
    workspace['desVar']("t11", "t10+t*aprog")
    workspace['desVar']("t12", "t11+ttransi")
    workspace['desVar']("t13", "t12+t*await")
    workspace['desVar']("t14", "t13+ttransi")
    workspace['desVar']("t15", "t14+t*asearch")
    workspace['desVar']("t16", "t15+ttransi")
    #workspace['desVar']("low_noise_option", 0)
    workspace['desVar']("low_noise_option", 0)
    workspace['envOption'](Symbol('analysisOrder'),  ['tran'])
    workspace['save'](Symbol('i'), "/M0/D")
    workspace['save'](Symbol('v'), "/vpl", "/vg", "/vds")
    workspace['temp'](27) 
    workspace['run']()

    x_t, y_vg = waveformExtraction(workspace, 'VT', '/vg')
    x_t, y_vpl = waveformExtraction(workspace, 'VT', '/vpl')
    x_t, y_vds = waveformExtraction(workspace, 'VT', '/vds')
    x_t, y_ids = waveformExtraction(workspace, 'IT', '/M0/D')
    
    # MW with Vt@I_THRESHOLD
    ## Extraction at progm
    t6 = workspace['VAR']('t6')
    t7 = workspace['VAR']('t7')
    t_progm = (t6 <= x_t) * (x_t <= t7)
    i_progm = (y_ids * t_progm)
    i_progm = i_progm[::-1]
    y_vpl_r = y_vpl[::-1]
    vthp = extractVth(i_progm, y_vpl_r)

    ## Extraction at progp
    t14 = workspace['VAR']('t14')
    t15 = workspace['VAR']('t15')
    t_progm = (t14 <= x_t) * (x_t <= t15)
    i_progm = (y_ids * t_progm)
    vthm = extractVth(i_progm, y_vpl)
    
    ## Resulting MW
    MW = vthp - vthm
    # print("High voltage", vthp, "and low one", vthm)
    # Theres a problem here with vthm, it seems to be always 1
    
    # MW with the floating gate voltage
    ## Extraction at progm
    t4 = workspace['VAR']('t4')
    t5 = workspace['VAR']('t5')
    vg_progp = ((t4 <= x_t) * (x_t <= t5)) * y_vg
    dvth_p = np.mean(vg_progp[vg_progp != 0])
    
    ## Extraction at progm
    t12 = workspace['VAR']('t12')
    t13 = workspace['VAR']('t13')
    vg_progm = ((t12 <= x_t) * (x_t <= t13)) * y_vg
    dvth_m = np.mean(vg_progm[vg_progm != 0])
    
    ## Resulting MW
    MW_f = dvth_p - dvth_m
    
    return MW, MW_f

def extractReadKPI(workspace, bit_cell, is_first_run=True):

    # Load the netlist
    if is_first_run:
        workspace['design'](TB_1_READ)

    workspace['analysis'](Symbol('tran'), Key('stop'), "50u",  Key('errpreset'), "conservative",  Key('binnum'), "")
    workspace['desVar']("vread", 250e-3)
    workspace['desVar']("vds", 250e-3)
    workspace['desVar']("vactivate", 0)
    workspace['desVar']("vsearchm", -1.5)
    workspace['desVar']("vsearchp", 1.5)
    workspace['desVar']("t0", 0)
    workspace['desVar']("vprogm", -1*bit_cell.get_Vprog())
    workspace['desVar']("vprogp", bit_cell.get_Vprog())
    workspace['desVar']("ttrans", 500e-9)
    workspace['desVar']("tfe", 8e-9)
    workspace['desVar']("L", bit_cell.get_L())
    workspace['desVar']("W", bit_cell.get_W())
    workspace['desVar']("psat", 0.157)
    workspace['desVar']("vc", 1.35)
    workspace['desVar']("Ar", bit_cell.get_Ar())
    workspace['desVar']("t", 1e-6)
    workspace['desVar']("aread", 5)
    workspace['desVar']("await", 1)
    workspace['desVar']("astart", 15)
    workspace['desVar']("aprog", bit_cell.get_aprog())
    workspace['desVar']("ttransi", 10e-9)
    workspace['desVar']("t1", "t0+t*astart")
    workspace['desVar']("vinit", "vprogp")
    workspace['desVar']("afe", "W*L*Ar")
    workspace['desVar']("pr", "psat*0.99")
    workspace['desVar']("t2", "t1+ttransi")
    workspace['desVar']("t3", "t2+t*aprog")
    workspace['desVar']("t4", "t3+ttransi")
    workspace['desVar']("t5", "t4+t*await")
    workspace['desVar']("t6", "t5+ttransi")
    workspace['desVar']("t7", "t6+t*aread")
    workspace['desVar']("t8", "t7+ttransi")
    workspace['desVar']("t9", "t8+t*aread")
    workspace['desVar']("t10", "t9+t*await")
    workspace['desVar']("t11", "t10+ttransi")
    workspace['desVar']("t12", "t11+t*aprog")
    workspace['desVar']("t13", "t12+ttransi")
    workspace['desVar']("t14", "t13+t*await")
    workspace['desVar']("t15", "t14+ttransi")
    workspace['desVar']("t16", "t15+t*aread")
    workspace['desVar']("t17", "t16+ttransi")
    workspace['desVar']("t18", "t17+t*aread")
    workspace['desVar']("low_noise_option", 0)
    workspace['envOption'](Symbol('analysisOrder'),  ['tran'])
    workspace['save'](Symbol('i'), "/M0/D")
    workspace['save'](Symbol('v'), "/vds")
    #workspace['save'](Symbol('v'), "/vpl", "/vg", "/vds")
    workspace['temp'](27) 
    workspace['run']()
    workspace['selectResult'](Symbol('tran'))

    #x_t, y_vpl = waveformExtraction(workspace, 'VT', '/vpl')
    #x_t, y_vg = waveformExtraction(workspace, 'VT', '/vg')
    x_t, y_vds = waveformExtraction(workspace, 'VT', '/vds')
    x_t, y_ids = waveformExtraction(workspace, 'IT', '/M0/D')
    
    # Power vector extraction
    y_pout = y_vds * y_ids
    
    # Reading KPI while programmed at vprogm
    # > from t5 to t7, transient from t5 to t6 and raw leakages from t6 to t7.
    t5 = workspace['VAR']('t5')
    t6 = workspace['VAR']('t6')
    t7 = workspace['VAR']('t7')
    """
    y_pout_read_progm = y_pout*((t5<x_t)*(x_t<t7))
    Er_progm = np.trapz(y_pout_read_progm, x=x_t)
    """
    y_i_list = []
    i = 0
    for val in y_ids*((t6<x_t)*(x_t<t7)):
       if val != 0:
          y_i_list.append(val)   	
    I0 = np.mean(y_i_list)
    
    # Reading KPI while programmed at vprogp
    # > from t14 to t16, transient from t14 to t15 and leakages from t15 to t16.
    t14 = workspace['VAR']('t14')
    t15 = workspace['VAR']('t15')
    t16 = workspace['VAR']('t16')
    """
    y_pout_read_progp = y_pout*((t14<x_t)*(x_t<t16))
    Er_progp = np.trapz(y_pout_read_progp, x=x_t)
    """
    y_i_list = []
    i = 0
    for val in y_ids*((t15<x_t)*(x_t<t16)):
       if val != 0:
          y_i_list.append(val)   	
    I1 = np.mean(y_i_list)
    
    I = [I0, I1]
    
    return I
    
def extractWriteKPI(workspace, bit_cell, is_first_run=True):
    # Extraction of Writing specs

    # Load the netlist
    if is_first_run:
        workspace['design'](TB_2_WRITE)
    
    workspace['analysis'](Symbol('tran'), Key('stop'), "50u",  Key('errpreset'), "conservative",  Key('binnum'), "")
    workspace['desVar']("Ar", bit_cell.get_Ar())
    workspace['desVar']("L", bit_cell.get_L())
    workspace['desVar']("W", bit_cell.get_W())
    workspace['desVar']("aprog", 5)
    workspace['desVar']("await", 1)
    workspace['desVar']("psat", 0.157)
    workspace['desVar']("t", 1e-6)
    workspace['desVar']("t0", 0)
    workspace['desVar']("tfe", 8e-9)
    workspace['desVar']("ttransi", 100e-9)
    workspace['desVar']("vc", 1.35)
    workspace['desVar']("vds", 250e-3)
    workspace['desVar']("vprogm", -4)
    workspace['desVar']("vprogp", 4)
    workspace['desVar']("afe", "W*L*Ar")
    workspace['desVar']("pr", "psat*0.99")
    workspace['desVar']("t1", "t0+t*await")
    workspace['desVar']("vinit", "vprogp")
    workspace['desVar']("t2", "t1+ttransi")
    workspace['desVar']("t3", "t2+t*aprog")
    workspace['desVar']("t4", "t3+ttransi")
    workspace['desVar']("t5", "t4+t*await")
    workspace['desVar']("t6", "t5+ttransi")
    workspace['desVar']("t7", "t6+t*aprog")
    workspace['desVar']("t8", "t7+ttransi")
    workspace['desVar']("t9", "t8+t*await")
    workspace['desVar']("t10", "t9+ttransi")
    workspace['desVar']("t11", "t10+t*aprog")
    workspace['desVar']("t12", "t11+ttransi")
    workspace['desVar']("t13", "t12+t*await")
    workspace['desVar']("t14", "t13+ttransi")
    workspace['desVar']("t15", "t14+t*aprog")
    workspace['desVar']("t16", "t15+ttransi")
    workspace['desVar']("t17", "t16+t*await")
    workspace['desVar']("t18", "t17+ttransi")
    workspace['desVar']("t19", "t18+t*aprog")
    workspace['desVar']("t20", "t19+ttransi")
    workspace['desVar']("t21", "t20+t*await")
    workspace['desVar']("t22", "t21+ttransi")
    workspace['desVar']("t23", "t22+t*aprog")
    workspace['desVar']("t24", "t23+ttransi")
    workspace['desVar']("low_noise_option", 0)
    workspace['envOption'](Symbol('analysisOrder'),  ['tran'])
    workspace['save'](Symbol('i'), "/V4/PLUS")
    workspace['save'](Symbol('v'), "/vpl", "/Pferro")
    #workspace['save'](Symbol('v'), "/vpl", "/vg", "/vds")
    workspace['temp'](27) 
    workspace['run']()
    
    x_t, y_vpl = waveformExtraction(workspace, 'VT', '/vpl')
    x_t, y_ipl = waveformExtraction(workspace, 'IT', '/V4/PLUS')
    x_t, y_pferro = waveformExtraction(workspace, 'VT', '/Pferro')

    y_pwrite_tot = y_vpl * y_ipl * -1 # Multiplied by -1 because current is taken on a source, not on load
    
    # Reading KPI whiling programming from 0 -> 1
    # > from t9  to t11, transient from t9  to t10 and raw leakages from t10 to t11.
    t9 = workspace['VAR']('t9')
    t11 = workspace['VAR']('t11')
    
    Lw01, Ew01, Psw01 = extractWriteKIPFromVector(x_t, y_pferro, y_pwrite_tot, t9, t11)

    # Reading KPI whiling programming from 1 -> 0
    # > from t17 to t19, transient from t17 to t18 and raw leakages from t18 to t19.
    t17 = workspace['VAR']('t17')
    t19 = workspace['VAR']('t19')

    Lw10, Ew10, Psw10 = extractWriteKIPFromVector(x_t, y_pferro, y_pwrite_tot, t17, t19)

    Lw = [Lw10, Lw01]
    Ew = [Ew10, Ew01]
    Psw = [Psw10, Psw01]

    return Lw, Ew, Psw
    
