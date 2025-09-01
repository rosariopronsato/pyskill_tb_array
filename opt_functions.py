import numpy as np

# def KPIToOptimizationList(self, *KPIs):
#     '''
#     Format chosen KPI into a column stack to be used by the optimization algorithm
#     Args:
#     ----------
#         * KPI : list of KPIs as strings
#     Returns:
#     --------
#         * <list> : each row has a set of KPI (as many coulums as KPIs)       
#     '''
#     out = []
#     for kpi in KPIs:
#         if hasattr(self, kpi):
#             if type(getattr(self, kpi)) == list:
#                 try:
#                     if kpi == "_I":
#                         ion, ioff = getattr(self, kpi)
#                         a = -ion/ioff # The optimization minimizes, so I need to invert the sign to maximize                            
#                     else: # case for _Ew, _Lw, _Psw
#                         a = max(getattr(self, kpi)) #The write energy has a list of two values, when you write a 1 and a 0. i keep the worst case
#                 except Exception as e:
#                     print(f"Warning: KPI {kpi} value not calculted. Error: {e}")
#                     a = 100 if ((kpi == "_Ew") or (kpi == "Lw") or (kpi == "_Psw")) else 0 #Safe values that will be disregarded if simulation didnt calculate the kpi
#                 out.append(a) 
#             elif ((kpi == "_MW") or (kpi == "_MW_f")):
#                 out.append(-getattr(self, kpi)) # The optimization minimizes, so I need to invert the sign to maximize
#             else:
#                 out.append(getattr(self, kpi))
#         else: 
#             print(kpi, " not declared as a Key Performance Indicator")
#     out = np.array(out).T.tolist()  # for the PyMOO library it has to be in a column stack rather than a row. then i convert it back from np.array to list

#     return out 

import numpy as np

def KPIToOptimizationList(obj, *KPIs):
    '''
    Format chosen KPI into a column stack to be used by the optimization algorithm.

    Args:
        obj : the object from which to extract KPI attributes
        *KPIs : variable number of KPI names as strings (e.g., "_I", "_Ew", "_MW")

    Returns:
        list : column vector with one value per KPI
    '''
    out = []
    for kpi in KPIs:
        if hasattr(obj, kpi):
            value = getattr(obj, kpi)
            if isinstance(value, list):
                try:
                    if kpi == "_I":
                        ion, ioff = value
                        a = -ion / ioff  # Invert sign to maximize Ion/Ioff in minimization
                    else:  # For _Ew, _Lw, _Psw, etc.
                        a = max(value)  # Worst case (e.g., max write energy)
                except Exception as e:
                    print(f"Warning: KPI {kpi} value not calculated. Error: {e}")
                    a = 100 if kpi in ["_Ew", "Lw", "_Psw"] else 0
                out.append(a)
            elif kpi in ["_MW", "_MW_f"]:
                out.append(-value)  # Maximize memory window
            else:
                out.append(value)
        else: 
            print(f"{kpi} not declared as a Key Performance Indicator")
    
    out = np.array(out).T.tolist()  # Ensure it's a column vector (not row)
    return out
