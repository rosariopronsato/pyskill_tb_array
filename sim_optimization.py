from bit_cell import BIT_CELL
from skillbridge import Workspace, Symbol
from bit_cell_extract_lib import extractMW, extractReadKPI, extractWriteKPI
from xbar_array import xBAR_ARRAY 
from array_extract_lib import *
from opt_functions import *
import numpy as np
import time
import os

import numpy as np
from pymoo.core.problem import Problem
from pymoo.optimize import minimize
from pymoo.algorithms.moo.nsga2 import NSGA2
from pymoo.operators.crossover.sbx import SBX
from pymoo.operators.mutation.pm import PM
from pymoo.operators.sampling.rnd import FloatRandomSampling
from pymoo.termination import get_termination
import matplotlib.pyplot as plt

POP_SIZE = 5
N_OFFSPRINGS = 5
GENERATIONS = 50

SIM_LIST = [0, 1]
    # 0 : Read KPI
    # 1 : Write KPI
    # 2 : I ratio KPI


n_simu = (POP_SIZE+N_OFFSPRINGS*(GENERATIONS-1))*len(SIM_LIST)

open('F_iterations.txt', 'w').close()
open('X_iterations.txt', 'w').close()

class MyProblem(Problem):

    def __init__(self):
        super().__init__(n_var=3,  #W, L, AR
                         n_obj=2, # Ion/Ioff, Ew
                         n_ieq_constr=1, # constraint: W*L*ar = 8fm2
                         xl=np.array([150e-9, 120e-9, 0.01]), #in order, Boudaries for W, L and ar
                         xu=np.array([3e-6, 3e-6, 0.5]))
        self.n_sim = 0

    def _evaluate(self, X, out, *args, **kwargs):
        n_eval = X.shape[0] #number of evaluations in this call. First time takes the value POP_SIZE, then N_OFFSPRINGS
        g1_results = np.zeros(n_eval)
        F_results = []

        # Initialization of the workspace
        ws = Workspace.open('rpronsato')

        # Initialization of the simulator
        
        ws['modelFile']("/home/rpronsato@inl34.ec-lyon.fr/HCMOS9A_109/corners.scs")
        ws['simulator']( Symbol('spectre'))
        ws['resultsDir']("/home/rpronsato@inl34.ec-lyon.fr/HCMOS9A_109/sim_outpath")
        # ws['modelFile']("/eda/Design_kits/globalfoundries/28SLP/pdk-28SLP_V1.1_4.0/MODEL/BB/Spectre/models/design.scs")
        # ws['modelFile']("/eda/Design_kits/globalfoundries/28SLP/pdk-28SLP_V1.1_4.0/MODEL/BB/Spectre/models/design_include.scs")

        aprog = 1
        vprog = 4

        bit_cells = [] #all the bitcells for one population evaluated
        arrays = []

        for i in range(n_eval):
            w = round(X[i, 0], 10)
            l = round(X[i, 1], 10)
            ar = round(X[i, 2], 2)
            b = BIT_CELL(w, l, ar, vprog, aprog)
            bit_cells.append(b)
            arrays.append(xBAR_ARRAY(3, 3, b))

        for sim in SIM_LIST:
                is_first_run = True
                for i in range(n_eval):  # Process each individual separately
                    self.n_sim +=1                
                    # bit_cell = bit_cells[i]
                    array = arrays[i]
                    print("=========================================================")
                    print("[{}/{}]Current simulation {} : Ar={:.2e}\t W={:.2e}\t L={:.2e}\t aprog={:.2e}\t vprog={:.2e}".format(self.n_sim , n_simu, sim, array.device.get_Ar(), array.device.get_W(), array.device.get_L(), aprog, vprog))
                    time1 = time.time()
                    try:
                        if sim == 0:

                            Eread = extract_reading_energy(ws, array, is_first_run)
                            array._Eread = Eread
                            print(f"> Eread: {Eread} J")
                            g1_results[i] = 8e-15 - l*l*ar # Compute constraints: W * L * ar > 8E-15 (pyMOO asks for <0 format)
                        elif sim == 1:
                            Eprog = extract_programming_energy(ws, array)
                            array._Eprog = Eprog
                            print(f"> Eprog: {Eprog} J")
                            g1_results[i] = 8e-15 - w*l*ar
                        elif sim == 2:
                            Iratio = extract_current_ratio(ws, array)
                            array._Ir = Iratio                            
                            print(f"> Iratio: {Iratio} ")
                            g1_results[i] = 8e-15 - w*l*ar
                        elif sim == 3:
                            pass
                        else:
                            print("error")
                    
                    except Exception as e: # We avoid loosing optimization results if a simulation crashes   
                        print(f"Warning: Simulation failed for W={w}, L={l}, ar={ar}. Skipping iteration. Error: {e}")
                    
                    time2 = time.time()              
                    print("> Extracted in {:.3} s".format(time2-time1))
                    is_first_run = False

        for array in arrays:
            F_results.append(KPIToOptimizationList(array, "_Eprog", "_Eread"))   # Ion/Ioff, Ew, Lw, Psw, Area     
           
        out["F"] = np.array(F_results)
        print(out["F"])
        out["G"] = g1_results[:, np.newaxis]  

        with open('X_iterations.txt', 'a') as file:
            np.savetxt(file, X) 
            file.write("\n") 

        with open('F_iterations.txt', 'a') as file:
            np.savetxt(file, out["F"]) 
            file.write("\n")        

             

algorithm = NSGA2(
    pop_size=POP_SIZE,
    n_offsprings=N_OFFSPRINGS,
    sampling=FloatRandomSampling(),
    crossover=SBX(prob=0.9, eta=15),
    mutation=PM(eta=20),
    eliminate_duplicates=True
)

termination = get_termination("n_gen", GENERATIONS)

problem = MyProblem()

time_op1 = time.time()

res = minimize(problem,
               algorithm,
               termination,
               seed=1,
               save_history=True,
               verbose=True)
time_op2 = time.time()

X = res.X
F = res.F


print("X data:", X)
print("F data:", F)


np.save("./outpath/X_results.npy", res.X)
F[:, 0] = -F[:, 0] # convert back to positive (since the MW was minimized for optimization)
np.save("./outpath/F_results.npy", res.F)


### Analysis of congvergence of this algorithm ######

X, F = res.opt.get("X", "F")

hist = res.history
print(len(hist))
np.save("./outpath/hist.npy", hist)

'''

n_evals = []             # corresponding number of function evaluations\
hist_F = []              # the objective space values in each generation
hist_cv = []             # constraint violation in each generation
hist_cv_avg = []         # average constraint violation in the whole population

for algo in hist:

    # store the number of function evaluations
    n_evals.append(algo.evaluator.n_eval)

    # retrieve the optimum from the algorithm
    opt = algo.opt

    # store the least contraint violation and the average in each population
    hist_cv.append(opt.get("CV").min())
    hist_cv_avg.append(algo.pop.get("CV").mean())

    # filter out only the feasible and append and objective space values
    feas = np.where(opt.get("feasible"))[0]
    hist_F.append(opt.get("F")[feas])

k = np.where(np.array(hist_cv) <= 0.0)[0].min()
print(f"At least one feasible solution in Generation {k} after {n_evals[k]} evaluations.")

# replace this line by `hist_cv` if you like to analyze the least feasible optimal solution and not the population
vals = hist_cv_avg

k = np.where(np.array(vals) <= 0.0)[0].min()
print(f"Whole population feasible in Generation {k} after {n_evals[k]} evaluations.")

plt.figure(figsize=(7, 5))
plt.plot(n_evals, vals,  color='black', lw=0.7, label="Avg. CV of Pop")
plt.scatter(n_evals, vals,  facecolor="none", edgecolor='black', marker="p")
plt.axvline(n_evals[k], color="red", label="All Feasible", linestyle="--")
plt.title("Convergence")
plt.xlabel("Function Evaluations")
plt.ylabel("Hypervolume")
plt.legend()

plt.savefig("hv.svg")
'''

print("Total time for optimization {} min. Population size={}, # offsprings={}, generations={}".format((time_op2-time_op1)/60, POP_SIZE, N_OFFSPRINGS, GENERATIONS))

''' 
Column Name	Meaning
n_gen ->	The generation number (iteration count of the algorithm).
n_eval ->	The cumulative number of function evaluations performed.
n_nds ->	The number of non-dominated solutions (Pareto-optimal solutions found so far).
cv_min ->	The minimumm     constraint violation found in the current population (should be zero if all solutions satisfy the constraints).
cv_avg ->	The average constraint violation across the population (should also decrease over time).
eps ->	    The improvement in Pareto front approximation compared to the previous generation (smaller values indicate convergence). If its small it means there's not a lot of improvements to do
indicator ->Tracks notable events in optimization (e.g., reaching ideal points, nadir points, or stagnation).
'''






