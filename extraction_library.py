import numpy as np
from scipy.integrate import cumulative_trapezoid
import statistics

### Set of functions for waveform extraction using SkillBridge ###

def waveformExtraction(workspace, type, node):
    """
    Extracts the x and y waveform data for a given signal node using SkillBridge.

    Parameters:
        - workspace: SkillBridge workspace object 
        - type (str): The type of waveform (e.g., 'VT', 'IT')
        - node (str): The name of the node (signal) to extract (e.g. '/vds', '/M0/D')

    Returns:
        - Tuple[x_vec: np.ndarray, y_vec: np.ndarray]: [time or frequency, signal values]
    """
    wave = workspace[type](node)
    y_wave = workspace.dr.get_waveform_y_vec(wave)
    y_vec = []
    for i in range(workspace.dr.vector_length(y_wave)):
        y_vec.append(workspace.dr.get_elem(y_wave, i))
 
    # x vector is same for all these y vector
    x_wave = workspace.dr.get_waveform_x_vec(wave)
    x_vec = []
    for i in range(workspace.dr.vector_length(x_wave)):
        x_vec.append(workspace.dr.get_elem(x_wave, i))

    return np.array(x_vec), np.array(y_vec)


def extractResponseTime(x,y):
    """
    Parameters:
        - x (np.ndarray): Time (corresponding to the signal samples)
        - y (np.ndarray): Signal values over time.

    Returns:
        - float: Time taken for the signal to go from 10% to  90–110%
    """
    y_start = y[0]
    y_final = y[-1]
    
    y_10_per = 0.1 * (y_final - y_start) + y_start
    y_90_per = 0.9 * (y_final - y_start) + y_start
    y_110_per = 1.1 * (y_final - y_start) + y_start
    
    y_above_10_per = np.copy(y)
    y_between_90_110_per = np.copy(y)
    
    if y_start < y_final: # croissante
       # t10%
       y_above_10_per = y > y_10_per
       # t90%--t110%
       y_between_90_110_per = (y>y_90_per) * (y<y_110_per)

    else: # decroissante
       # t10%
       y_above_10_per = y < y_10_per
       # t90%--t110%
       y_between_90_110_per = (y<y_90_per) * (y>y_110_per)

    indice = np.nonzero(y_above_10_per)[0][0]
    t10 = x[indice]
    if indice > 0:  
       t10 = x[indice-1] + (x[indice] - x[indice-1]) * (y_10_per - y[indice-1])/(y[indice] - y[indice-1])

    samp_size = len(y)
    indice = np.nonzero(y_between_90_110_per)[0][0]
    t90_110 = x[indice]

    if (indice < samp_size) and (y[indice] != y[indice-1]):
      if y_start < y_final: # croissante
         if y[indice-1] >= y_110_per: # ET que derni�re valeur par le dessus
             t90_110 = x[indice-1] + (x[indice] - x[indice-1]) * (y_110_per - y[indice-1])/(y[indice] - y[indice-1])
         else: # sinon forcement par dessous
             t90_110 = x[indice-1] + (x[indice] - x[indice-1]) * (y_90_per - y[indice-1])/(y[indice] - y[indice-1])
      else: # d�croissante
         if y[indice-1] <= y_110_per: # ET que derni�re valeur par le dessous
             t90_110 = x[indice-1] + (x[indice] - x[indice-1]) * (y_110_per - y[indice-1])/(y[indice] - y[indice-1])
         else:
             t90_110 = x[indice-1] + (x[indice] - x[indice-1]) * (y_90_per - y[indice-1])/(y[indice] - y[indice-1])
    tr10_in_90_110 = t90_110 - t10
    
    """print("X : ",x)
    print("Y : ",y)
    print("start Y: ", y[0])
    print("stop Y: ", y[-1])
    print(y_10_per, y_90_per, y_110_per)
    print(">10% ", y_above_10_per, np.nonzero(y_above_10_per)[0][0])
    print("110>>90% ", y_between_90_110_per, np.nonzero(y_between_90_110_per)[0][0])
    print(t10, t90_110, tr10_in_90_110)"""
    
    return tr10_in_90_110  


def extractVectorBetween(x, y, x_start, x_stop):
    """
    Extracts a portion of the signal between two time points.

    Parameters:
        - x (np.ndarray): Time (corresponding to the signal samples)
        - y (np.ndarray): Signal values over time
        - x_start (float): Start time for extraction
        - x_stop (float): Stop time for extraction

    Returns:
        - Tuple[np.ndarray, np.ndarray]: Slices of x and y arrays corresponding to the time interval [x_start, x_stop].
   """
    
    x_bool = np.copy(x)
    x_bool = (x >= x_start) * (x <= x_stop)
    size = sum(x_bool)
    
    indice_start = np.nonzero(x_bool)[0][0] 
    indice_stop = np.nonzero(x_bool)[0][-1] 
    
    x_extracted = x[indice_start:indice_stop+1:] 
    y_extracted = y[indice_start:indice_stop+1:]

    return x_extracted, y_extracted



import numpy as np

def detect_pulse(x, y, vpulse=4.0, vhold=0.0):
    """
    Detects the positive and negative pulses in a voltage waveform

    Args:
        - x (np.ndarray): time vector
        - y (np.ndarray): voltage vector
        - vpulse (float): voltage level of the pulse
        - vhold (float): hold voltage level before/after the pulses

    Returns:
        - Tuple[float, float]: Tuple of (time, V) points that delimit a pulse
    """

    filters = ()
    in_pulse = False
    start_time = None
    flag = False
    i = 1

    if vpulse > 0:
        while ((not flag) and (i < len(y))):
            if not in_pulse and y[i-1] < (vpulse*0.005) and y[i] > (vpulse*0.005):
                # Pulse starts
                start_time = x[i]
                in_pulse = True
                # print("start time: ", start_time)
            elif in_pulse and y[i-1] == vpulse and y[i] < vpulse:
                # Pulse ends
                end_time = x[i]
                # print("end time: ", end_time)
                filters = (start_time, end_time)
                in_pulse = False
                flag = True
            i+=1
            # print(in_pulse)
    else:
        while ((not flag) and (i < len(y))):
            if not in_pulse and y[i-1] == vhold and y[i] < vhold:
                # Negative pulse starts
                start_time = x[i]
                in_pulse = True
            elif in_pulse and y[i-1] == vhold and y[i] > vpulse:
                # Negative pulse ends
                end_time = x[i]
                filters = (start_time, end_time)
                in_pulse = False  
                flag = True   
            i+=1  

    return filters


def extract_pulses_segments(x, y, vpulse, vhold=0.0):
    """
    Extracts waveform segments corresponding to a pulse

    Args:
        - x (np.ndarray): time vector
        - y (np.ndarray): voltage vector
        - vpulse (float): voltage level of the positive pulse
        - vhold (float): hold voltage level before/after the pulses.

    Returns:
        List[Tuple[np.ndarray, np.ndarray]]: List of (x_segment, y_segment) for each pulse.
    """

    pulses = detect_pulse(x, y, vpulse, vhold)
    segments = []

    for start_time, end_time in [pulses]:
        indices = (x >= start_time) & (x <= end_time)
        segments.append((x[indices], y[indices]))

    return segments


def calculate_pulse_energy(x, v, i, vpulse=4.0, vhold=0.0):
    """
    Calculates energy consumption during a single detected pulse.

    Args:
        - x (np.ndarray): time vector 
        - v (np.ndarray): voltage waveform 
        - i (np.ndarray): current waveform 
        - vpulse (float): voltage of the pulse 
        - vhold (float): voltage baseline

    Returns:
        float: Total write energy (in Joules).
    """
    # print(x)
    # print(v)
    start_time, end_time = detect_pulse(x, v, vpulse, vhold)
    print("pulse start time: ", start_time)
    print("pulse end time: ", end_time)

    indices = (x >= start_time) & (x <= end_time) # boolean mask

    x_sliced = x[indices]
    v_sliced = v[indices]
    i_sliced = i[indices] 

    # Integrate power to get energy
    Ew_accumulated = cumulative_trapezoid(i_sliced * v_sliced, x_sliced, initial=0)
    Ew = Ew_accumulated[-1]

    return Ew

def calculate_current_ratio(x, v, i, vread=1):
    start_time1, end_time1 = detect_pulse(x, v, vread)

    indices = (x >= start_time1) & (x <= end_time1) # boolean mask

    i_sliced = i[indices] 
    i_lvt = statistics.median(i_sliced)

    indices2 = x > end_time1

    x_2 = x[indices2]
    v_2 = v[indices2]
    i_2 = i[indices2]     

    start_time2, end_time2 = detect_pulse(x_2, v_2, vread)

    indices_neg = (x >= start_time2) & (x <= end_time2) # boolean mask

    i_sliced_neg = i[indices_neg] 
    i_hvt = statistics.median(i_sliced_neg)

    return i_lvt/i_hvt
