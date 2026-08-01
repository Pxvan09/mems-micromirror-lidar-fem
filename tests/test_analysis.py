"""Known-answer and failure-mode tests for the FEM post-processing core."""
from __future__ import annotations
import numpy as np
import pandas as pd
import pytest
from micromirror_fem.static import fit_static_sweep
from micromirror_fem.modal import summarize_modes
from micromirror_fem.capacitance import analyze_capacitance_sweep
from micromirror_fem.transient import analyze_transient
from micromirror_fem.tolerance import analyze_tolerance_sweep
from micromirror_fem.io.comsol_loader import load_static_sweep


def test_static_fit_recovers_known_pull_in():
    K, tm=30000.,10.5; th=np.linspace(.01,tm/3*.98,40); V=np.sqrt(K*th*(1-th/tm)**2)
    r=fit_static_sweep(V,th); assert r.theta_max_deg==pytest.approx(tm,rel=.02); assert r.r_squared>.999

def test_modal_identifies_drive_mode_and_separation():
    df=pd.DataFrame({'mode':[1,2,3],'label':['Torsional (drive)','Piston','In-plane'],'freq_hz':[2462.5,5310.,8120.]})
    s=summarize_modes(df); assert s.drive_freq_hz==2462.5; assert s.separation_hz==pytest.approx(2847.5)

def test_modal_refuses_unidentified_drive_mode():
    df=pd.DataFrame({'mode':[1,2],'label':['Mode A','Mode B'],'freq_hz':[1000.,2000.]})
    with pytest.raises(ValueError,match='no mode label'): summarize_modes(df)

def test_capacitance_differential_sensitivity_and_mismatch():
    th=np.linspace(-1,1,21); A=7.4143+.12*th; B=7.4313-.11*th
    r=analyze_capacitance_sweep(pd.DataFrame({'tilt_angle_deg':th,'cap_arm_A_fF':A,'cap_arm_B_fF':B}))
    assert r.mismatch_pct==pytest.approx(100*abs(7.4143-7.4313)/((7.4143+7.4313)/2),rel=1e-6)
    assert r.dCdiff_dtheta==pytest.approx(.23,rel=1e-6)
    assert r.dCdiff_dtheta_fF_per_rad==pytest.approx(.23*180/np.pi,rel=1e-6)

def test_capacitance_rejects_duplicate_angle():
    df=pd.DataFrame({'tilt_angle_deg':[0,0,1,2,3,4],'cap_arm_A_fF':[7]*6,'cap_arm_B_fF':[7]*6})
    with pytest.raises(ValueError,match='unique'): analyze_capacitance_sweep(df)

def test_transient_recovers_frequency_damping_and_q():
    fs=200000.; t=np.arange(0,5e-3,1/fs); ss=2.22; fd=2458.; z=.03
    wn=2*np.pi*fd/np.sqrt(1-z*z); y=ss-np.exp(-z*wn*t)*np.cos(2*np.pi*fd*t)
    r=analyze_transient(t,y); assert r.damped_freq_hz==pytest.approx(fd,rel=.02); assert r.damping_ratio_zeta==pytest.approx(z,rel=.25); assert r.quality_factor_Q==pytest.approx(1/(2*z),rel=.25)

def test_transient_rejects_unsorted_time():
    with pytest.raises(ValueError,match='strictly increasing'): analyze_transient(np.array([0,.2,.1]+list(np.arange(.3,2.0,.1))),np.arange(20.))

def test_tolerance_sensitivity_known_slope():
    x=np.arange(18.,23.); slope=8.95; y=2444+slope*(x-18); r=analyze_tolerance_sweep(pd.DataFrame({'thickness_um':x,'torsional_freq_hz':y})); assert r.slope_hz_per_um==pytest.approx(slope); assert r.sensitivity_pct_per_um==pytest.approx(100*slope/r.freq_nominal_hz)

def test_loader_rejects_missing_columns(tmp_path):
    p=tmp_path/'bad.csv'; pd.DataFrame({'voltage_V':[0,1]}).to_csv(p,index=False)
    with pytest.raises(ValueError,match='missing expected columns'): load_static_sweep(p)

def test_loader_rejects_nan(tmp_path):
    p=tmp_path/'bad.csv'; pd.DataFrame({'voltage_V':[0,1],'tilt_angle_deg':[0,np.nan]}).to_csv(p,index=False)
    with pytest.raises(ValueError,match='NaN/Inf'): load_static_sweep(p)


def test_installed_pipeline_importable():
    """Regression: installed CLI pipeline must live inside the package."""
    from micromirror_fem.pipeline import main
    assert callable(main)


def test_installed_pipeline_importable():
    """Regression: installed CLI pipeline must live inside the package."""
    from micromirror_fem.pipeline import main
    assert callable(main)
