import Init

set_option maxRecDepth 8192
set_option maxHeartbeats 8000000

namespace EV424.DigitBaseCompare01

abbrev Digits := Nat × Nat × Nat

def cases : List Digits :=
  (List.range 8).flatMap fun a =>
    (List.range 8).flatMap fun b =>
      (List.range 8).map fun c => (a, b, c)

def posMod (base : Nat) (xs : Digits) : Nat :=
  ((xs.1 * base + xs.2.1) * base + xs.2.2) % 3

def sumMod (xs : Digits) : Nat :=
  (xs.1 + xs.2.1 + xs.2.2) % 3

def octalPrediction (xs : Digits) : Nat :=
  (xs.1 + 2 * xs.2.1 + xs.2.2) % 3

def same (base : Nat) (xs : Digits) : Bool :=
  decide (posMod base xs = sumMod xs)

theorem ev424_case_count : cases.length = 512 := by decide

theorem ev424_decimal_rows : cases.all (same 10) = true := by decide

theorem ev424_octal_rows :
    cases.all (fun xs =>
      decide (posMod 8 xs = octalPrediction xs) &&
      (same 8 xs == decide (xs.2.1 % 3 = 0))) = true := by decide

theorem ev424_base_counts :
    (cases.filter (same 10)).length = 512 ∧
    (cases.filter (same 8)).length = 192 ∧
    (cases.filter (fun xs => !(same 8 xs))).length = 320 := by decide

theorem ev424_octal_witness : posMod 8 (0, 1, 0) = 2 ∧ sumMod (0, 1, 0) = 1 := by decide

end EV424.DigitBaseCompare01
#print axioms EV424.DigitBaseCompare01.ev424_case_count
#print axioms EV424.DigitBaseCompare01.ev424_decimal_rows
#print axioms EV424.DigitBaseCompare01.ev424_octal_rows
#print axioms EV424.DigitBaseCompare01.ev424_base_counts
#print axioms EV424.DigitBaseCompare01.ev424_octal_witness
