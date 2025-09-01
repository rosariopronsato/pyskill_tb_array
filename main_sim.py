from bit_cell import BIT_CELL
from skillbridge import Workspace, Symbol
from xbar_array import xBAR_ARRAY 
from array_extract_lib import *
import time


bit_cell = BIT_CELL(150e-9, 130e-9, 0.01, 4, 1)
array = xBAR_ARRAY(3, 3, bit_cell)

ws = Workspace.open('rpronsato')

# Initialization of the simulator
ws['simulator']( Symbol('spectre'))
ws['resultsDir']("/home/rpronsato@inl34.ec-lyon.fr/HCMOS9A_109/sim_outpath")
ws['modelFile']("/home/rpronsato@inl34.ec-lyon.fr/HCMOS9A_109/corners.scs")


time1 = time.time()
Eprog = extract_programming_energy(ws, array)
array._Eprog = Eprog
print(f"> Eprog: {Eprog} J")

is_first_run = False

Eread = extract_reading_energy(ws, array, is_first_run)
array._Eread = Eread
print(f"> Eread: {Eread} J")

Iratio = extract_current_ratio(ws, array)
print(f"> Iratio: {Iratio} ")

time2 = time.time()

print("sim time: ", time2-time1)