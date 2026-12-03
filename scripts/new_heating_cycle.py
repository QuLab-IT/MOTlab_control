import csv
import matplotlib.pyplot as plt
import time
import sys

from datetime import datetime
from instrumental.drivers.vacuum.ngc import NGC2D, Gauge, GaugeSelection
from utils import initialize_pressure_gauge, initialize_relay, initialize_serial_connection, load_config, read_temperature_data

TEMPERATURE_NUMBER = 4          #TODO




#----------------SETUP FUNCTIONS!!!!!!!-------------------------------------

def initialize_plot():
    plt.ion()  # Interactive mode

    # Temperature plot
    figtemp=plt.figure(1)       #Use then figtemp.show()!!


    thermistors = [             #Update names and order!!       TODO
        "Sublimation pump",
        "Chamber sleeve",
        "Bellow sleeve",
        "Metal interface",
        "Ion pump",
        "Quartz cube",
    ]

    temp_lines = [ax1.plot([], [], label=thermistors[i])[0] for i in range(TEMPERATURE_NUMBER)]
    ax1.set_ylim(10, 125)  # Temperature range
    ax1.set_xlabel('Time')
    ax1.set_ylabel('Temperature (°C)')
    ax1.legend()
    
    # Pressure plot
    figpress=plt.figure(2)


    pressure_line, = ax2.plot([], [], label='Pressure')
    ax2.set_yscale('log')  # Use log scale for pressure
    ax2.set_xlabel('Time')
    ax2.set_ylabel('Pressure (mbar)')
    ax2.legend()

    return figpress, figtemp, (ax1, ax2), (pressure_line, temp_lines)


def progress_temp_plot(temp_values, time_seconds, temps, temp_lines, ax1, figtemp):

    if temp_values:
        # Update temperature data
        for i in range(TEMPERATURE_NUMBER):
            temps[i].append(temp_values[i])
        
        # Update temperature plot
        for i in range(TEMPERATURE_NUMBER):
            temp_lines[i].set_data(time_seconds, temps[i])
        ax1.set_xlim(min(time_seconds), max(time_seconds))
        ax1.set_ylim(min(min(t) for t in temps) - 5, max(max(t) for t in temps) + 5)
        
        # Redraw the plot
        figtemp.canvas.draw()
        figtemp.canvas.flush_events()

def progress_pressure_plot(pressure, time_seconds, pressures, pressure_line, ax2, figpress):
    if pressure:
        # Update pressure data
        pressures.append(pressure)
        pressure_line.set_data(time_seconds, pressures)
        # Update pressure plot
        ax2.set_xlim(min(time_seconds), max(time_seconds))
        ax2.set_ylim(min(pressures) * 0.1, max(pressures) * 10)

        # Redraw the plot
        figpress.canvas.draw()
        figpress.canvas.flush_events()



if __name__ == "__main__":
    # --- Configuration --- 
    TARGET_TEMP_C = 120.0  # Final target temperature in Celsius
    # INITIAL_TEMP_C is read from the sensor afterwards
    MAX_RAMP_RATE_C_MIN = 0.5 # Maximum heating rate in Celsius per minute
    SIMULATION_STEP_S = 0   # Update interval in seconds (adjust based on sensor read time) ???????????????????? TODO
    MAX_TEMP_DIFERENCE = 30     #Maximum temperature difference between quartz cube sensor and metal joint, ↙
                                #to prevent cracking due to the expansion of the soldering
    # ---------------------       CTRL+SHIFT+U+2193 = Down arrow!

    while True:
        ser = None
        try:
            run_heating_cycle(
                goal_temperature=TARGET_TEMP_C,
                max_rate_c_per_min=MAX_RAMP_RATE_C_MIN,
                time_step_s=SIMULATION_STEP_S
            )

        except KeyboardInterrupt:
            print("\nHeating cycle interrupted by user.")
                                                                                    #APAGAR 1 DOS TAPOS!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!TODO!!!!!!!!!!!!!!!!!!!!!
            chamber_relay = initialize_relay("192.168.31.53", "labmottec@gmail.com", "MP2018-2023Laser")
            bellow_relay = initialize_relay("192.168.31.251", "labmottec@gmail.com", "MP2018-2023Laser")
            chamber_relay.turnOff()
            bellow_relay.turnOff()

        except Exception as e:
            print(f"An error occurred: {e}")
            
            chamber_relay = initialize_relay("192.168.31.53", "labmottec@gmail.com", "MP2018-2023Laser")
            bellow_relay = initialize_relay("192.168.31.251", "labmottec@gmail.com", "MP2018-2023Laser")
            chamber_relay.turnOff()
            bellow_relay.turnOff()

        finally:
            if ser and ser.is_open:
                ser.close()
                print("Serial port closed.")
                chamber_relay = initialize_relay("192.168.31.53", "labmottec@gmail.com", "MP2018-2023Laser")
                bellow_relay = initialize_relay("192.168.31.251", "labmottec@gmail.com", "MP2018-2023Laser")
                chamber_relay.turnOff()
                bellow_relay.turnOff()
                break
