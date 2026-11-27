;---------------------------------------------------------------------------
; HW04 - GaN-based LED - Sentaurus Device Editor (SDE) structure
; Layer stack (top -> bottom):
;   p-contact | p-GaN | p-AlGaN EBL (x=0.30) | GaN spacer |
;   InGaN QW (x = @xIn@, HW04) | GaN barrier | n-GaN | n-contact
; Units: um
;---------------------------------------------------------------------------

;---------------------------------------------------------------------------
; Definition of constants
;---------------------------------------------------------------------------

; Layer thicknesses [um]
(define t_pGaN    0.07)   ; p-GaN contact layer (70 nm)
(define t_EBL     0.04)   ; p-AlGaN electron blocking layer (40 nm)
(define t_spacer  0.005)  ; GaN spacer (5 nm)
(define t_QW      0.003)  ; InGaN quantum well (3 nm)
(define t_barrier 0.005)  ; GaN barrier (5 nm)
(define t_nGaN    0.3)    ; n-GaN layer (300 nm)

; Compositions
(define x_Al 0.30)        ; Al content in the EBL
(define x_In @xIn@)       ; In content in the QW (Workbench variable xIn: 0.10 ref, also 0.05 0.15 0.20)

; Doping [cm^-3]
(define N_p   5e19)       ; p-GaN (Mg)
(define N_EBL 5e19)       ; p-AlGaN (Mg)
(define N_n   5e18)       ; n-GaN (Si)

;---------------
; Coordinates used for structure definition
;---------------
; Vertical coordinates (y increases going down, p-side on top)
(define Ytop     0.0)
(define Y_pGaN   (+ Ytop     t_pGaN))     ; p-GaN / EBL interface
(define Y_EBL    (+ Y_pGaN   t_EBL))      ; EBL / spacer interface
(define Y_spacer (+ Y_EBL    t_spacer))   ; spacer / QW interface
(define Y_QW     (+ Y_spacer t_QW))       ; QW / barrier interface
(define Y_barr   (+ Y_QW     t_barrier))  ; barrier / n-GaN interface
(define Ybot     (+ Y_barr   t_nGaN))     ; bottom of the device
(define Xmin 0)
(define Xmax 1)   ; Device width = 1 um

;---------------------------------------------------------------------------
; Build epi structure
;---------------------------------------------------------------------------

; p-GaN contact layer
(sdegeo:create-rectangle
  (position Xmin Ytop 0)
  (position Xmax Y_pGaN 0)
  "GaN" "pGaN0")

; p-AlGaN electron blocking layer
(sdegeo:create-rectangle
  (position Xmin Y_pGaN 0)
  (position Xmax Y_EBL 0)
  "AlGaN" "EBL0")

; GaN spacer
(sdegeo:create-rectangle
  (position Xmin Y_EBL 0)
  (position Xmax Y_spacer 0)
  "GaN" "spacer0")

; InGaN quantum well
(sdegeo:create-rectangle
  (position Xmin Y_spacer 0)
  (position Xmax Y_QW 0)
  "InGaN" "QW0")

; GaN barrier
(sdegeo:create-rectangle
  (position Xmin Y_QW 0)
  (position Xmax Y_barr 0)
  "GaN" "barrier0")

; n-GaN layer
(sdegeo:create-rectangle
  (position Xmin Y_barr 0)
  (position Xmax Ybot 0)
  "GaN" "nGaN0")

;---------------------------------------------------------------------------
; "Build" device: contacts
;---------------------------------------------------------------------------

(define Ycontact (+ Ytop 0.0001))

(define p.metal (sdegeo:create-rectangle (position Xmin Ytop 0) (position Xmax Ycontact 0) "Metal" "tmp.pcontact"))
(define n.metal (sdegeo:create-rectangle (position Xmin (- Ybot 0.0001) 0) (position Xmax Ybot 0) "Metal" "tmp.ncontact"))

; Define electrodes
(sdegeo:define-contact-set "pcontact")
(sdegeo:set-current-contact-set "pcontact")
(sdegeo:set-contact-boundary-edges p.metal)
(sdegeo:delete-region p.metal)

(sdegeo:define-contact-set "ncontact")
(sdegeo:set-current-contact-set "ncontact")
(sdegeo:set-contact-boundary-edges n.metal)
(sdegeo:delete-region n.metal)

;---------------------------------------------------------------------------
; Composition (mole fraction) and doping
;---------------------------------------------------------------------------

; Al content in the EBL
(sdedr:define-constant-profile "Const.EBL.x" "xMoleFraction" x_Al)
(sdedr:define-constant-profile-region "Place.EBL.x" "Const.EBL.x" "EBL0")

; In content in the QW
(sdedr:define-constant-profile "Const.QW.x" "xMoleFraction" x_In)
(sdedr:define-constant-profile-region "Place.QW.x" "Const.QW.x" "QW0")


;---------------------------------------------------------------------------
; Meshing
; define-refinement-size arguments: name xmax ymax xmin ymin  [um]
;---------------------------------------------------------------------------

; 1) Global: whole device
(sdedr:define-refinement-window "Pl.global" "Rectangle"
  (position Xmin Ytop 0) (position Xmax Ybot 0))
(sdedr:define-refinement-size "Ref.global" 0.2 0.05 0.1 0.05)
(sdedr:define-refinement-placement "Ref.global" "Ref.global" "Pl.global")

; 2) Junction: from 20 nm below the p-contact to 50 nm below the QW
(sdedr:define-refinement-window "Pl.junction" "Rectangle"
  (position Xmin (+ Ytop 0.02) 0)
  (position Xmax (+ Y_QW 0.05) 0))
(sdedr:define-refinement-size "Ref.junction" 0.5 0.005 0.02 0.002)
(sdedr:define-refinement-placement "Ref.junction" "Ref.junction" "Pl.junction")

; 3) QW: the QW plus 1 nm (0.001 um) on each side
(sdedr:define-refinement-window "Pl.QW" "Rectangle"
  (position Xmin (- Y_spacer 0.001) 0)
  (position Xmax (+ Y_QW 0.001) 0))
(sdedr:define-refinement-size "Ref.QW" 0.5 0.0003 0.02 0.0001)
(sdedr:define-refinement-placement "Ref.QW" "Ref.QW" "Pl.QW")

; 4) Contact: from the metal/p-GaN interface, 20 nm into the semiconductor
(sdedr:define-refinement-window "Pl.contact" "Rectangle"
  (position Xmin Ytop 0) (position Xmax (+ Ytop 0.02) 0))
(sdedr:define-refinement-size "Ref.contact" 0.5 0.001 2e-8 5e-9)
(sdedr:define-refinement-placement "Ref.contact" "Ref.contact" "Pl.contact")

;---------------------------------------------------------------------------
(sde:set-meshing-command "snmesh -a -c boxmethod")
(sdedr:append-cmd-file "")
(sde:build-mesh "snmesh" "-a -c boxmethod" "n@node@")
;---------------------------------------------------------------------------
