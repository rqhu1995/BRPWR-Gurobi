"""MILP instance dataloader — reads unified HDF5 (schema v1).

Replaces the previous per-station txt reading path. Path now points to a
single `.h5` file per instance (resources/datasets_h5/{N}_{I}.h5).

Time units are seconds throughout, matching the HDF5 @units_time attribute.
"""
from .config import parser
import h5py
import numpy as np


args = parser.parse_args()

# set the random seed to be the same as the instance number
np.random.seed(args.inst_no)

n_station = args.n_station
n_truck = args.n_truck
n_repairer = args.n_repairer
n_intervals = args.n_intervals
single_truck_capacity = args.truck_capacity
time_interval = args.time_interval
t_load = args.t_load
t_repair = args.t_repair
inst_no = args.inst_no
end_period = n_intervals
has_repairer = args.has_repairer
heuristics = args.heuristics
mode = args.mode
exp_label = args.exp_label
n_threads = args.num_threads

h5_path = f"resources/datasets_h5/{n_station}_{inst_no}.h5"

with h5py.File(h5_path, "r") as _f:
    assert _f.attrs["units_time"] == "seconds", (
        f"Expected seconds, got {_f.attrs['units_time']}"
    )
    assert _f.attrs["num_stations"] == n_station, (
        f"n_station mismatch: file has {_f.attrs['num_stations']}, "
        f"argument says {n_station}"
    )

    station_capacity_arr = _f["stations/capacity"][:]
    station_current_usable_arr = _f["stations/current_usable"][:]
    station_target_usable_arr = _f["stations/target_usable"][:]
    station_current_broken_arr = _f["stations/current_broken"][:]
    time_matrix = _f["time_matrix"][:]

    assert _f["eudf/linear_diss"].attrs["present"], (
        f"{h5_path}: eudf/linear_diss missing (required for MILP)"
    )
    # linear_diss_tables[i] is a 2D numpy array shape [K_i, 6], cols:
    # p, b, alpha, beta, gamma, slack. Indexed by 0-based station index.
    linear_diss_tables = [_f[f"eudf/linear_diss/{i}"][:] for i in range(n_station)]

station_capacity = [10000] + [int(v) for v in station_capacity_arr]
station_inventory_usable = [10000] + [int(v) for v in station_current_usable_arr]
station_target = [0] + [int(v) for v in station_target_usable_arr]
station_inventory_broken = [0] + [int(v) for v in station_current_broken_arr]

truck_capacity = [single_truck_capacity] * n_truck

trip_time = time_matrix
trip_time_man = np.ceil(trip_time * 1.68)
trip_time_interval = np.ceil(trip_time / time_interval).astype(int)
trip_time_interval[trip_time_interval == 0] = 1
trip_time_man_interval = np.ceil(trip_time_man / time_interval).astype(int)
trip_time_man_interval[trip_time_man_interval == 0] = 1
