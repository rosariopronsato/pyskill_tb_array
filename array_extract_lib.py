
from xbar_array import xBAR_ARRAY 
from extraction_library import *

from skillbridge import Workspace
from skillbridge import Key
from skillbridge import Symbol

TB_0_READ_WRITE = "/home/rpronsato@inl34.ec-lyon.fr/HCMOS9A_109/simulations/TB_3x3_XBAR_read/spectre/schematic/netlist/netlist"
TB_1_I_RATIO = "/home/rpronsato@inl34.ec-lyon.fr/HCMOS9A_109/simulations/TB_3x3_XBAR_Iratio/spectre/schematic/netlist/netlist"

def extract_programming_energy(workspace, array, is_first_run=True):
    
    # Load the netlist
    if is_first_run:
        workspace['design'](TB_0_READ_WRITE)

    workspace['analysis'](Symbol('tran'), Key('stop'), "20u", Key('step'), "1n")

    workspace['desVar']("R_parast", array.Rparast)
    workspace['desVar']("C_parast", array.Cparast)  
    workspace['desVar']("efe", 30)
    workspace['desVar']("vc", 1.35)
    workspace['desVar']("psat", 0.157)
    workspace['desVar']("W", array.device._W)             
    workspace['desVar']("L", array.device._L)            
    workspace['desVar']("Ar", array.device._Ar)             
    workspace['desVar']("tfe", 8e-9)            

    workspace['desVar']("atot", "W*L")
    workspace['desVar']("pr", "psat*0.99")
    workspace['desVar']("afe", "W*L*Ar")

    workspace['envOption'](Symbol('analysisOrder'), ['tran'])

    workspace['save'](Symbol('i'), "/V_WL2/PLUS")
    workspace['save'](Symbol('v'), "/WL2")

    workspace['run']()

    x_t, y_vin = waveformExtraction(workspace, 'VT','/WL2')
    x_t, y_iin = waveformExtraction(workspace,'IT','/V_WL2/PLUS')

 
    Eprog = calculate_pulse_energy(x_t, y_vin, -y_iin)

    return Eprog

def extract_reading_energy(workspace, array, is_first_run=True):

    # Load the netlist
    if is_first_run:
        workspace['design'](TB_0_READ_WRITE)

    workspace['analysis'](Symbol('tran'), Key('stop'), "20u", Key('step'), "1n")

    workspace['desVar']("R_parast", array.Rparast)
    workspace['desVar']("C_parast", array.Cparast)  
    workspace['desVar']("efe", 30)
    workspace['desVar']("vc", 1.35)
    workspace['desVar']("psat", 0.157)
    workspace['desVar']("W", array.device._W)             
    workspace['desVar']("L", array.device._L)            
    workspace['desVar']("Ar", array.device._Ar)             
    workspace['desVar']("tfe", 8e-9)            

    workspace['desVar']("atot", "W*L")
    workspace['desVar']("pr", "psat*0.99")
    workspace['desVar']("afe", "W*L*Ar")

    workspace['envOption'](Symbol('analysisOrder'), ['tran'])

    workspace['save'](Symbol('i'), "/I21/C")
    workspace['save'](Symbol('v'), "/BL2")


    workspace['run']()

    x_t, y_vin = waveformExtraction(workspace, 'VT','/BL2')
    x_t, y_iin = waveformExtraction(workspace,'IT','/I21/C')


    Eread = calculate_pulse_energy(x_t, y_vin, y_iin, 2)

    return Eread


def extract_current_ratio(workspace, array, is_first_run=True):
   
    # Load the netlist
    if is_first_run:
        workspace['design'](TB_1_I_RATIO)

    workspace['analysis'](Symbol('tran'), Key('stop'), "15u", Key('step'), "1n")

    workspace['desVar']("R_parast", array.Rparast)
    workspace['desVar']("C_parast", array.Cparast)  
    workspace['desVar']("efe", 30)
    workspace['desVar']("vc", 1.35)
    workspace['desVar']("psat", 0.157)
    workspace['desVar']("W", array.device._W)             
    workspace['desVar']("L", array.device._L)            
    workspace['desVar']("Ar", array.device._Ar)             
    workspace['desVar']("tfe", 8e-9)            

    workspace['desVar']("atot", "W*L")
    workspace['desVar']("pr", "psat*0.99")
    workspace['desVar']("afe", "W*L*Ar")

    workspace['envOption'](Symbol('analysisOrder'), ['tran'])

    workspace['save'](Symbol('v'), "/BL2")
    workspace['save'](Symbol('i'), "/col2/PLUS")

    workspace['run']()

    x_t, y_vread = waveformExtraction(workspace, 'VT','/BL2')
    x_t, y_iout = waveformExtraction(workspace,'IT','/col2/PLUS')

    I_ratio = calculate_current_ratio(x_t, y_vread, y_iout, 2)
    
    return I_ratio