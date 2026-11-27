* ===========================================================================
* HW04 - GaN SQW LED, current-voltage sweep 0 V -> 3.2 V (Sentaurus Device)
* Paste into: right-click the sdevice column -> Edit Input -> Commands
* Based on the HW03 file (same physics), with:
*   - EBL doping as a Workbench variable
*   - Quasistationary ramp of the source vs from 0 V to 3.2 V (tutorial TCAD04)
*
* Project-table variables (names are case sensitive), reference values first:
*   sde     xIn     : In mole fraction in the QW            0.10 (also 0.05 0.15 0.20)
*   sdevice Na_pGaN : acceptor concentration in the p-GaN   2e19 (also 4e19 6e19)
*   sdevice Wk      : metal/p-GaN Schottky workfunction     5.15 (also 4.8 5.3)
*   sdevice PE      : polarization activation factor        0.3  (extra: 0 0.6)
*   sdevice Na_EBL  : acceptor concentration in the EBL     1e19 (extra: 3e18 3e19)
*   sdevice Rs, Rp  : series and shunt resistors            10 , 1e6 (as HW03)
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
      Radiative
    )
    hBarrierTunneling "NLM_contact"
  }

  * ---- Dopants as traps, added to the total doping (as in HW03) ----
  Physics (Region="pGaN0") {
    Traps((Acceptor Level Conc=@Na_pGaN@ EnergyMid=0.15 FromValBand EnergySig=0.05 TrapVolume=1e-7 Add2TotalDoping))
  }

  Physics (Region="EBL0") {
    Traps((Acceptor Level Conc=@Na_EBL@ EnergyMid=0.15 FromValBand EnergySig=0.1 TrapVolume=1e-7 Add2TotalDoping))
  }

  Physics (Region="spacer0") {
    Traps((Donor Level Conc=1E17 EnergyMid=0.05 FromCondBand EnergySig=0.01 TrapVolume=1e-7 Add2TotalDoping))
  }

  Physics (Region="QW0") {
    Traps((Donor Level Conc=1E17 EnergyMid=0.05 FromCondBand EnergySig=0.01 TrapVolume=1e-7 Add2TotalDoping))
  }

  Physics (Region="barrier0") {
    Traps((Donor Level Conc=1E17 EnergyMid=0.05 FromCondBand EnergySig=0.01 TrapVolume=1e-7 Add2TotalDoping))
  }

  Physics (Region="nGaN0") {
    Traps((Donor Level Conc=1E18 EnergyMid=0.05 FromCondBand EnergySig=0.01 TrapVolume=1e-7 Add2TotalDoping))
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
    RadiativeRecombination
    eCurrent/Vector hCurrent/Vector
  }
}

* ---- Circuit (as HW03) ----
System {
  Vsource_pset vs (vv 0) { dc = 0 }
  Resistor_pset serie_res (vv in) { resistance = @Rs@ }
  diode D1 (pcontact=in ncontact=0)
  Resistor_pset shunt_res (in 0) { resistance = @Rp@ }
  Plot "n@node@_sys_des.plt" (v(vv) v(in) i(D1 in))
}

* ---- Numerics (as HW03) ----
Math {
  Method = Blocked
  Submethod = Super
  Number_Of_Threads = 4
  Extrapolate
  RelErrControl
  Iterations = 25
  EquilibriumSolution(Iterations = 1000)
  ExtendedPrecision
  Digits = 8
  RHSMin = 1E-20
  NonLocal "NLM_contact" (Electrode = "pcontact" length = 15e-7)
}

* ---- Solve: equilibrium, then DC sweep of vs from 0 V to 3.2 V ----
* t goes from 0 to 1 during the ramp, so the source voltage is V = 3.2 * t:
*   2.0 V -> t = 0.625    2.5 V -> t = 0.78125    3.0 V -> t = 0.9375    3.2 V -> t = 1
Solve {
  NewCurrentFile = "n@node@_p_"
  Coupled (Iterations=10000 LinesearchDamping=1e-5) { Poisson }
  Coupled (Iterations=10000 LinesearchDamping=1e-5) { Poisson Electron Hole Contact Circuit }
  Plot (FilePrefix = "n@node@_zero")

  Quasistationary (
    InitialStep=0.01 Minstep=1e-8 MaxStep=0.01
    Goal { Parameter=vs.dc Voltage=3.2 }
  ) {
    Coupled { Poisson Electron Hole Contact Circuit }
    Plot (FilePrefix="n@node@_0V"   Time=(0))
    Plot (FilePrefix="n@node@_2p0V" Time=(0.625))
    Plot (FilePrefix="n@node@_2p5V" Time=(0.78125))
    Plot (FilePrefix="n@node@_3p0V" Time=(0.9375))
    Plot (FilePrefix="n@node@_3p2V" Time=(1))
    Plot (FilePrefix="n@node@_I=1e-03_" When(Contact = D1.pcontact Current = 0.001) NoOverwrite)
  }
}
