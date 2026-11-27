* ===========================================================================
* HW05 (AA 2026/27) - GaN triple-QW LED, optical characteristics (Sentaurus Device)
* Paste into: right-click the sdevice column -> Edit Input -> Commands
* Based on the HW04 file (same physics and doping), with:
*   - three QWs (regions QW1 QW2 QW3) and barriers (barrier1 barrier2 barrier3), doped as the HW04 QW/barrier
*   - SRH (non-radiative) recombination added next to Radiative
*   - lifetime tau set in sdevice.par through the Workbench variable tau
*   - n-GaN doping as a Workbench variable (optional question)
*   - sweep to 5 V, solutions saved at 12 currents from 0.01 mA to 30 mA (3 per decade, as the HW05 sheet asks)
*   - SRH and total recombination added to the saved quantities
*
* Project-table variables (names are case sensitive), values for HW05:
*   sde     xIn     : In mole fraction in the QWs           0.15
*   sde     xAl     : Al mole fraction in the EBL           0.30 (optional: 0.25 0.10)
*   sdevice tau     : non-radiative (SRH) lifetime [s]       1e-9 1e-8 1e-7
*   sdevice Na_pGaN : acceptor concentration in the p-GaN   2e19
*   sdevice Wk      : metal/p-GaN Schottky workfunction     5.15
*   sdevice PE      : polarization activation factor        0.3
*   sdevice Na_EBL  : acceptor concentration in the EBL     1e19
*   sdevice Nd_nGaN : donor concentration in the n-GaN      1e18 (optional: 1e17 1e19)
*   sdevice Rs, Rp  : series and shunt resistors            10 , 1e6
* ===========================================================================

File {
  Grid      = "@tdr@"
  Parameter = "@parameter@"
  Output    = "@log@"
  Current   = "@plot@"
  Plot      = "@tdrdat@"
}

Device diode {

  * ---- Electrodes: Schottky on the p-side, ohmic on the n-side ----
  Electrode {
    { Name="pcontact" Voltage=0 Schottky workfunction=@Wk@ }
    { Name="ncontact" Voltage=0 EqOhmic }
  }

  * ---- Global physics ----
  Physics {
    AreaFactor = 1e6
    Mobility (DopingDep Highfieldsaturation)
    EffectiveIntrinsicDensity (Nobandgapnarrowing)
    Fermi
    Temperature = 300
    Thermionic
    DefaultParametersFromFile          * use the parameter files of the MaterialDB
    Piezoelectric_Polarization (strain Activation=@PE@)
    Recombination (
      SRH                              * non-radiative, lifetime tau = taumax in sdevice.par
      Radiative
    )
    hBarrierTunneling "NLM_contact"
  }

  * ---- Dopants as traps, added to the total doping (as in HW03/HW04) ----
  Physics (Region="pGaN0") {
    Traps((Acceptor Level Conc=@Na_pGaN@ EnergyMid=0.15 FromValBand EnergySig=0.05 TrapVolume=1e-7 Add2TotalDoping))
  }

  Physics (Region="EBL0") {
    Traps((Acceptor Level Conc=@Na_EBL@ EnergyMid=0.15 FromValBand EnergySig=0.1 TrapVolume=1e-7 Add2TotalDoping))
  }

  Physics (Region="spacer0") {
    Traps((Donor Level Conc=1E17 EnergyMid=0.05 FromCondBand EnergySig=0.01 TrapVolume=1e-7 Add2TotalDoping))
  }

  Physics (Region="QW1") {
    Traps((Donor Level Conc=1E17 EnergyMid=0.05 FromCondBand EnergySig=0.01 TrapVolume=1e-7 Add2TotalDoping))
  }

  Physics (Region="barrier1") {
    Traps((Donor Level Conc=1E17 EnergyMid=0.05 FromCondBand EnergySig=0.01 TrapVolume=1e-7 Add2TotalDoping))
  }

  Physics (Region="QW2") {
    Traps((Donor Level Conc=1E17 EnergyMid=0.05 FromCondBand EnergySig=0.01 TrapVolume=1e-7 Add2TotalDoping))
  }

  Physics (Region="barrier2") {
    Traps((Donor Level Conc=1E17 EnergyMid=0.05 FromCondBand EnergySig=0.01 TrapVolume=1e-7 Add2TotalDoping))
  }

  Physics (Region="QW3") {
    Traps((Donor Level Conc=1E17 EnergyMid=0.05 FromCondBand EnergySig=0.01 TrapVolume=1e-7 Add2TotalDoping))
  }

  Physics (Region="barrier3") {
    Traps((Donor Level Conc=1E17 EnergyMid=0.05 FromCondBand EnergySig=0.01 TrapVolume=1e-7 Add2TotalDoping))
  }

  Physics (Region="nGaN0") {
    Traps((Donor Level Conc=@Nd_nGaN@ EnergyMid=0.05 FromCondBand EnergySig=0.01 TrapVolume=1e-7 Add2TotalDoping))
  }

  * ---- Quantities saved for Sentaurus Visual ----
  Plot {
    BandGap Affinity
    ConductionBand ValenceBand eQuasiFermiEnergy hQuasiFermiEnergy
    eDensity hDensity
    eMobility hMobility
    eVelocity hVelocity
    ElectricField/Vector
    Potential SpaceCharge
    eBarrierTunneling hBarrierTunneling
    eTrappedCharge hTrappedCharge
    NonLocal
    xMoleFraction
    DonorConcentration AcceptorConcentration
    RadiativeRecombination SRHRecombination TotalRecombination
    eCurrent/Vector hCurrent/Vector
  }
}

* ---- Circuit (as HW03/HW04) ----
System {
  Vsource_pset vs (vv 0) { dc = 0 }
  Resistor_pset serie_res (vv in) { resistance = @Rs@ }
  diode D1 (pcontact=in ncontact=0)
  Resistor_pset shunt_res (in 0) { resistance = @Rp@ }
  Plot "n@node@_sys_des.plt" (time() v(vv) v(vv,in) v(in) i(shunt_res,0) i(D1,0) i(serie_res,in) i(D1 in))
}

* ---- Numerics (as TCAD05/06) ----
Math {
  Method = Blocked
  Submethod = Super
  Number_Of_Threads = 4
  Extrapolate
  RelErrControl
  Iterations = 100
  DirectCurrentComputation
  EquilibriumSolution(Iterations = 1000)
  ExtendedPrecision
  Digits = 8
  RHSMin = 1E-20
  NonLocal "NLM_contact" (Electrode = "pcontact" length = 15e-7)
}

* ---- Solve: equilibrium, then DC sweep of vs from 0 V to 5 V (as TCAD05/06) ----
* Solutions are saved at 12 currents, 3 per decade (A ... L). The L-I curve comes from the radiative rate in
* these files. The HW05 band diagrams use A (0.01 mA) and J (10 mA).
Solve {
  NewCurrentFile = "n@node@_p_"
  Coupled (Iterations=10000 LinesearchDamping=1e-5) { Poisson }
  Coupled (Iterations=10000 LinesearchDamping=1e-5) { Poisson Electron Hole Contact Circuit }
  Plot (FilePrefix = "n@node@_zero")

  Quasistationary (
    InitialStep=0.05 Minstep=1e-8 MaxStep=0.01
    Goal { Parameter=vs.dc Voltage=5 }
  ) {
    Coupled { Poisson Electron Hole Contact Circuit }
    Plot (FilePrefix="n@node@_0V" Time=(0))
    Plot (FilePrefix="n@node@_A_I=1e-05_" When(Contact = D1.pcontact Current = 1e-05) NoOverwrite)
    Plot (FilePrefix="n@node@_B_I=2e-05_" When(Contact = D1.pcontact Current = 2e-05) NoOverwrite)
    Plot (FilePrefix="n@node@_C_I=5e-05_" When(Contact = D1.pcontact Current = 5e-05) NoOverwrite)
    Plot (FilePrefix="n@node@_D_I=1e-04_" When(Contact = D1.pcontact Current = 1e-04) NoOverwrite)
    Plot (FilePrefix="n@node@_E_I=2e-04_" When(Contact = D1.pcontact Current = 2e-04) NoOverwrite)
    Plot (FilePrefix="n@node@_F_I=5e-04_" When(Contact = D1.pcontact Current = 5e-04) NoOverwrite)
    Plot (FilePrefix="n@node@_G_I=1e-03_" When(Contact = D1.pcontact Current = 1e-03) NoOverwrite)
    Plot (FilePrefix="n@node@_H_I=2e-03_" When(Contact = D1.pcontact Current = 2e-03) NoOverwrite)
    Plot (FilePrefix="n@node@_I_I=5e-03_" When(Contact = D1.pcontact Current = 5e-03) NoOverwrite)
    Plot (FilePrefix="n@node@_J_I=1e-02_" When(Contact = D1.pcontact Current = 1e-02) NoOverwrite)
    Plot (FilePrefix="n@node@_K_I=2e-02_" When(Contact = D1.pcontact Current = 2e-02) NoOverwrite)
    Plot (FilePrefix="n@node@_L_I=3e-02_" When(Contact = D1.pcontact Current = 3e-02) NoOverwrite)
  }
}
