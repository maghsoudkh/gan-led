;---------------------------------------------------------------------------
; HW05 (AA 2026/27) - GaN-based triple-QW LED - Sentaurus Device Editor (SDE) structure
; Layer stack (top -> bottom):
;   p-contact | p-GaN 70 nm | p-AlGaN EBL 40 nm (x = @xAl@) | GaN spacer 5 nm |
;   QW1 3 nm | barrier1 5 nm | QW2 3 nm | barrier2 5 nm | QW3 3 nm | barrier3 5 nm |
;   n-GaN 300 nm | n-contact      (InGaN QWs, x = @xIn@)
; Units: um
;---------------------------------------------------------------------------

;---------------------------------------------------------------------------
; Definition of constants
;---------------------------------------------------------------------------

; Layer thicknesses [um]
(define t_pGaN    0.07)   ; p-GaN contact layer (70 nm)
(define t_EBL     0.04)   ; p-AlGaN electron blocking layer (40 nm)
(define t_spacer  0.005)  ; GaN spacer (5 nm)
(define t_QW      0.003)  ; each InGaN quantum well (3 nm)
(define t_barrier 0.005)  ; each GaN barrier (5 nm)
(define t_nGaN    0.3)    ; n-GaN layer (300 nm)

; Compositions
(define x_Al @xAl@)       ; Al content in the EBL (Workbench variable xAl: 0.30; optional question 0.25 0.10)
(define x_In @xIn@)       ; In content in the three QWs (Workbench variable xIn: 0.15)

;---------------
; Coordinates used for structure definition
;---------------
; Vertical coordinates (y increases going down, p-side on top)
(define Ytop     0.0)
(define Y_pGaN   (+ Ytop     t_pGaN))     ; p-GaN / EBL interface
(define Y_EBL    (+ Y_pGaN   t_EBL))      ; EBL / spacer interface
(define Y_spacer (+ Y_EBL    t_spacer))   ; spacer / QW1 interface
(define Y_QW1    (+ Y_spacer t_QW))       ; QW1 / barrier1
(define Y_b1     (+ Y_QW1    t_barrier))  ; barrier1 / QW2
(define Y_QW2    (+ Y_b1     t_QW))       ; QW2 / barrier2
(define Y_b2     (+ Y_QW2    t_barrier))  ; barrier2 / QW3
(define Y_QW3    (+ Y_b2     t_QW))       ; QW3 / barrier3
(define Y_b3     (+ Y_QW3    t_barrier))  ; barrier3 / n-GaN
(define Ybot     (+ Y_b3     t_nGaN))     ; bottom of the device
(define Xmin 0)
(define Xmax 1)   ; Device width = 1 um

;---------------------------------------------------------------------------
; Build epi structure
;---------------------------------------------------------------------------

(sdegeo:create-rectangle (position Xmin Ytop 0)     (position Xmax Y_pGaN 0)   "GaN"   "pGaN0")
(sdegeo:create-rectangle (position Xmin Y_pGaN 0)   (position Xmax Y_EBL 0)    "AlGaN" "EBL0")
(sdegeo:create-rectangle (position Xmin Y_EBL 0)    (position Xmax Y_spacer 0) "GaN"   "spacer0")
(sdegeo:create-rectangle (position Xmin Y_spacer 0) (position Xmax Y_QW1 0)    "InGaN" "QW1")
(sdegeo:create-rectangle (position Xmin Y_QW1 0)    (position Xmax Y_b1 0)     "GaN"   "barrier1")
(sdegeo:create-rectangle (position Xmin Y_b1 0)     (position Xmax Y_QW2 0)    "InGaN" "QW2")
(sdegeo:create-rectangle (position Xmin Y_QW2 0)    (position Xmax Y_b2 0)     "GaN"   "barrier2")
(sdegeo:create-rectangle (position Xmin Y_b2 0)     (position Xmax Y_QW3 0)    "InGaN" "QW3")
(sdegeo:create-rectangle (position Xmin Y_QW3 0)    (position Xmax Y_b3 0)     "GaN"   "barrier3")
(sdegeo:create-rectangle (position Xmin Y_b3 0)     (position Xmax Ybot 0)     "GaN"   "nGaN0")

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
; Composition (mole fraction)
;---------------------------------------------------------------------------

; Al content in the EBL
(sdedr:define-constant-profile "Const.EBL.x" "xMoleFraction" x_Al)
(sdedr:define-constant-profile-region "Place.EBL.x" "Const.EBL.x" "EBL0")

; In content in the three QWs
(sdedr:define-constant-profile "Const.QW.x" "xMoleFraction" x_In)
(sdedr:define-constant-profile-region "Place.QW1.x" "Const.QW.x" "QW1")
(sdedr:define-constant-profile-region "Place.QW2.x" "Const.QW.x" "QW2")
(sdedr:define-constant-profile-region "Place.QW3.x" "Const.QW.x" "QW3")

;---------------------------------------------------------------------------
; Meshing
; define-refinement-size arguments: name xmax ymax xmin ymin  [um]
;---------------------------------------------------------------------------

; 1) Global: whole device
(sdedr:define-refinement-window "Pl.global" "Rectangle"
  (position Xmin Ytop 0) (position Xmax Ybot 0))
(sdedr:define-refinement-size "Ref.global" 0.2 0.05 0.1 0.05)
(sdedr:define-refinement-placement "Ref.global" "Ref.global" "Pl.global")

; 2) Junction: from 20 nm below the p-contact to 50 nm below the last QW
(sdedr:define-refinement-window "Pl.junction" "Rectangle"
  (position Xmin (+ Ytop 0.02) 0)
  (position Xmax (+ Y_QW3 0.05) 0))
(sdedr:define-refinement-size "Ref.junction" 0.5 0.005 0.02 0.002)
(sdedr:define-refinement-placement "Ref.junction" "Ref.junction" "Pl.junction")

; 3) Active region: the three QWs and the barriers between them, plus 1 nm on each side
(sdedr:define-refinement-window "Pl.QW" "Rectangle"
  (position Xmin (- Y_spacer 0.001) 0)
  (position Xmax (+ Y_QW3 0.001) 0))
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
