#!/usr/bin/env python3
"""Generate q_DL2.js (and notes/DL2.md) from the Exam 2 drug list.

Source table: Pharmacology_Exam_2_Drug_List.pdf, the course's official Exam 2
drug list (the PDF header credits Joshua Farias, Class of 2025), with columns Drug / MOA / SOA /
Side effects-ADRs / Extra-key information and sections Neuromuscular,
Cholinergic, Adrenergic, RAAS.  Colour code: green agonist, red antagonist,
blue indirect antagonist, purple donor.

Each drug's class and receptor is checked against Dr. Gottlieb's slides where
a slide names the drug (Autonomic Nervous System.pdf, PCOL-NMJ_PCOL_2026s_pptx.pdf,
PCOL-Cholinergic-26s.pdf, PCOL-Adrenergic_PCOL-26s_PTII_pptx.pdf, PCOL-RAAS_26s.pdf)
and his lectures.  Where list and slide disagree the slide wins and the item
carries a `note`; where he is explicit, his words win over both.  Every
disagreement is listed in notes/DL2.md.

Items stay in his scope (mechanism, site of action, adverse reactions, drug-drug
interactions; no uses or brand names as answers) and in his formats ("Which of
the following describes the mechanism of action of X?", "X is most likely to
cause", select-all).  Every option's `why` says by mechanism why it is right or
wrong.  `concept` also steers the app's Explain-more link (app.js LINKS2, with
the sub as fallback), so a concept names the drug or class the item teaches.

Posting rule: questions are posted only for topics whose slides and lecture
transcript have both been received; all sections have now been taught (HELD is
empty) and every item that is not REMOVED is posted.  The adrenergic deck
(PCOL-Adrenergic_PCOL-26s_PTII_pptx.pdf) was taught on 10/6 from slide 1 through
mirtazapine (slide 32): adrenergic items whose drugs he taught that day are
posted (ADR_RELEASED, by concept).  On 10/7 he taught the rest of the deck
(slides 33–85), which releases every remaining adrenergic item (TQ7).  The
nitric oxide/PDE items are released by concept too (NO_RELEASED, from TQ7), and
the RAAS items were verified against the 10/8 deck and transcript.  Anything not
released would stay held (HELD_CONCEPTS).

Transcripts 10/6 and 10/7 (adrenergic deck slides 1–32 and 33–85): each released
adrenergic or nitric oxide item carries his words as its quote, the deck slides
and '; transcript 10/6' or '; transcript 10/7' in its cite, and source 'both'
(TQ6, TQ7).

Transcript 10/5 (rest of the NMJ deck, whole cholinergic deck): every NMJ and
cholinergic item he discussed carries his words as its quote, '; transcript 10/5'
in its cite and source 'both'.  Where he is explicit he wins over list and slide
(the other version goes in a `note`); his exam-scope statements remove items
(REMOVED, ids kept) or rewrite them.

Run from src/:  python3 gen_druglist2.py
"""
import json, re, os

LIST = 'Pharmacology_Exam_2_Drug_List.pdf'
NMJ = 'PCOL-NMJ_PCOL_2026s_pptx.pdf'
CHO = 'PCOL-Cholinergic-26s.pdf'
ADR = 'PCOL-Adrenergic_PCOL-26s_PTII_pptx.pdf'
ANS = 'Autonomic Nervous System.pdf'
RAAS = 'PCOL-RAAS_26s.pdf'

def cite(page, *slides):
    """page: list page (int or 'N–M'); slides: (deck, 'slide N' text) pairs."""
    s = f'{LIST} page {page}'
    for deck, sl in slides:
        s += f'; {deck} slide {sl}'
    return s

# --------------------------------------------------------------------------
# The table as parsed (one row per drug group on the list).
# status: 'slide' = class/receptor confirmed on the named slide(s);
#         'list'  = no slide names the drug; list wording kept, cited to list only.
# --------------------------------------------------------------------------
ROWS = [
 # ---------------- NEUROMUSCULAR ----------------
 dict(sec='nmj', page='1', colour='agonist', drugs=['Acetylcholine'],
      moa='Nicotinic & muscarinic; depolarizing agent (agonist)', soa='All over body',
      adr='DUMBBELSS', key='Diarrhea, Urination, Miosis, Bradycardia, Bronchial constriction, Emesis, Lacrimation, Salivation, Stimulation (CNS)',
      status='slide', slides=f'{NMJ} slides 7, 12; {ANS} slides 13, 24'),
 dict(sec='nmj', page='1', colour='agonist', drugs=['Varenicline (Chantix)'],
      moa='α4/β2 Nn partial agonist', soa='CNS (Nn)',
      adr='Headache, insomnia, suicidal thoughts, depression, flatulence', key='FDA warning of mood and behavioral changes; used for smoking cessation',
      status='slide', slides=f'{NMJ} slides 7–9'),
 dict(sec='nmj', page='1', colour='agonist', drugs=['Succinylcholine'],
      moa='Depolarizing agent (agonist) (neuromuscular blockade – nicotinic)', soa='NMJ (Nm); can affect autonomic (PNS / SNS) ganglia',
      adr='NMJ paralysis; hyperkalemia, HTN & arrhythmias, muscle pain (myalgia), hyperthermia',
      key='Phase 1: binds to ACh binding space and keeps all Na+ channels open (cannot repolarize). Phase 2: blocks Na+ channels (cannot depolarize)',
      status='slide', slides=f'{NMJ} slides 12, 19–26'),
 dict(sec='nmj', page='1', colour='indirect antagonist', drugs=['Physostigmine'],
      moa='Cholinesterase inhibitor (AChE antagonist)', soa='CNS & periphery', adr='DUMBBELSS',
      key='Penetrates CNS / cross BBB; treatment for anti-muscarinic poisoning (atropine)',
      status='slide', slides=f'{NMJ} slide 39'),
 dict(sec='nmj', page='1–2', colour='indirect antagonist', drugs=['Donepezil (Aricept)', 'Rivastigmine (Exelon)', 'Galantamine'],
      moa='Cholinesterase inhibitor (AChE antagonist)', soa='CNS & periphery', adr='DUMBBELSS',
      key='Lipophilic → cross BBB; used for dementia / Alzheimer’s; galantamine: longer t1/2 than physostigmine',
      status='slide', slides=f'{NMJ} slides 40–41'),
 dict(sec='nmj', page='2', colour='indirect antagonist', drugs=['Pyridostigmine', 'Neostigmine'],
      moa='Cholinesterase inhibitor (AChE antagonist)', soa='NMJ', adr='DUMBBELS; no CNS effects',
      key='DO NOT cross BBB; reverse the effects of curare / treatment of myasthenia gravis',
      status='slide', slides=f'{NMJ} slide 39'),
 dict(sec='nmj', page='2', colour='indirect antagonist', drugs=['Edrophonium'],
      moa='Cholinesterase inhibitor (AChE antagonist)', soa='NMJ', adr='DUMBBELS; no CNS effects',
      key='Used for diagnosis of myasthenia gravis or medication dose adjustments; short duration of action / reversible',
      status='slide', slides=f'{NMJ} slide 38'),
 dict(sec='nmj', page='2', colour='indirect antagonist', drugs=['Echothiophate'],
      moa='Organophosphate inhibitor of acetylcholinesterase enzyme', soa='M3 receptor in ciliary muscle (eye)',
      adr='Miosis and blurred vision, lacrimation, stinging / redness of eye', key='Ophthalmology treatment glaucoma',
      status='slide', slides=f'{NMJ} slides 42–45'),
 dict(sec='nmj', page='2', colour='antagonist', drugs=['Botulinum toxin (Botox)'],
      moa='Prevent ACh release', soa='Presynaptic terminal', adr='Muscle relaxation', key='Cleaves sites on SNARE protein',
      status='slide', slides=f'{NMJ} slides 46–50'),
 dict(sec='nmj', page='2', colour='antagonist', drugs=['Curare & curare-like', 'Mivacurium', 'Vecuronium', 'Rocuronium', 'Pancuronium', 'Tubocurarine'],
      moa='NON-depolarizing agent; direct competitive antagonist → binds to ACh binding space', soa='NMJ',
      adr='NMJ paralysis; histamine release, hypotension & tachycardia; no CNS effect',
      key='Doesn’t allow ACh to bind; ACh is required for muscle contraction',
      status='slide', slides=f'{NMJ} slides 10, 12, 19, 27–32'),
 # ---------------- CHOLINERGIC ----------------
 dict(sec='chol', page='2', colour='agonist', drugs=['Acetylcholine', 'Methacholine', 'Carbachol', 'Bethanechol'],
      moa='Non-selective muscarinic agonist (M1, M2, M3)', soa='Central and periphery', adr='DUMBBELSS', key='',
      status='slide', slides=f'{CHO} slides 11–13'),
 dict(sec='chol', page='3', colour='agonist', drugs=['Pilocarpine', 'Cevimeline'],
      moa='Non-selective muscarinic agonist (M1, M2, M3)', soa='Central and periphery', adr='DUMBBELSS',
      key='Treatment of dry mouth (enhance salivation) / glaucoma',
      status='slide', slides=f'{CHO} slides 11, 12, 14'),
 dict(sec='chol', page='3', colour='antagonist', drugs=['Atropine'],
      moa='Non-selective muscarinic antagonist (M1, M2, M3) = “anti-cholinergic”', soa='Central and periphery',
      adr='Anti-DUMBBELSS: tachycardia, mydriasis, constipation, dry mouth, bronchial dilation, drowsiness',
      key='Treatment of organophosphate poisoning (severe DUMBBELSS); treatment of muscarinic agonist overdose',
      status='slide', slides=f'{CHO} slides 17–20, 32; {NMJ} slide 44'),
 dict(sec='chol', page='3', colour='antagonist', drugs=['Scopolamine'],
      moa='Non-selective muscarinic antagonist (M1, M2, M3)', soa='CNS – penetrate CNS more rapidly',
      adr='Anti-DUMBBELSS (anti-emesis)', key='Used to treat motion sickness',
      status='slide', slides=f'{CHO} slides 17, 24'),
 dict(sec='chol', page='3', colour='antagonist', drugs=['Benztropine (Cogentin)'],
      moa='Non-selective muscarinic antagonist (M1, M2, M3)', soa='CNS', adr='Anti-DUMBBELSS', key='Used to treat Parkinson’s',
      status='slide', slides=f'{CHO} slide 25 (drug and use named; class from the deck section, slides 17–32)'),
 dict(sec='chol', page='3', colour='antagonist', drugs=['Tropicamide'],
      moa='Muscarinic antagonist', soa='Eyes', adr='Anti-DUMBBELSS', key='Used for pupil dilation (block M3)',
      status='slide', slides=f'{CHO} slide 26'),
 dict(sec='chol', page='3', colour='antagonist', drugs=['Ipratropium (Atrovent)'],
      moa='Non-selective muscarinic antagonist (M1, M2, M3)', soa='Lungs', adr='Anti-DUMBBELSS', key='Short-acting muscarinic antagonist (SAMA)',
      status='slide', slides=f'{CHO} slide 28'),
 dict(sec='chol', page='3', colour='antagonist', drugs=['Tiotropium (Spiriva)'],
      moa='SELECTIVE muscarinic antagonist (M1 & M3)', soa='Lungs', adr='Anti-DUMBBELSS; heart rate not affected because it does not target M2',
      key='Long-acting muscarinic antagonist (LAMA)',
      status='slide', slides=f'{CHO} slide 28'),
 dict(sec='chol', page='4', colour='antagonist', drugs=['Aclidinium', 'Umeclidinium'],
      moa='Muscarinic antagonist', soa='Lungs', adr='Anti-DUMBBELSS', key='Long-acting muscarinic antagonist (LAMA)',
      status='slide', slides=f'{CHO} slide 28 (high affinity for M3; LAMA label is list only)'),
 dict(sec='chol', page='4', colour='antagonist', drugs=['Oxybutynin (Ditropan)', 'Tolterodine (Detrol)', 'Fesoterodine (Toviaz)', 'Solifenacin (Vesicare)', 'Darifenacin', 'Trospium'],
      moa='Non-selective muscarinic antagonist (M1, M2, M3); all are more selective for M3', soa='M3 in bladder',
      adr='All have potential to cause anti-DUMBBELSS; xerostomia and constipation (M3)',
      key='Solifenacin, darifenacin and trospium are most selective for M3 → least likely to cause anti-DUMBBELSS; used to treat overactive bladder',
      status='slide', slides=f'{CHO} slides 29–30'),
 dict(sec='chol', page='4', colour='donor', drugs=['Nitroglycerine', 'Nitroprusside', 'Isosorbide di / mononitrate'],
      moa='Donate nitric oxide; NO → sGC → ↑cGMP', soa='Endothelium of blood vessels (M3)', adr='Vasodilation; lower blood pressure',
      key='cGMP is a potent vasodilator', status='slide', slides=f'{ADR} slides 62, 67, 74 (10/7; CONFLICT: the NO donors bypass endothelial M3)'),
 dict(sec='chol', page='4', colour='indirect antagonist', drugs=['Sildenafil (Viagra)', 'Tadalafil (Cialis)', 'Vardenafil'],
      moa='Blocks PDE → increase cGMP', soa='Endothelium of blood vessels (M3)', adr='Vasodilation; lower blood pressure',
      key='Blocks enzyme that breaks down cGMP = more cGMP; used to treat erectile dysfunction', status='slide', slides=f'{ADR} slides 68–74 (PDE; 10/7, sildenafil and tadalafil named aloud, vardenafil not)'),
 # ---------------- ADRENERGIC ----------------
 dict(sec='adr', page='4', colour='agonist', drugs=['Phenylephrine'],
      moa='α1 agonist', soa='Blood vessels; eyes', adr='HTN, burning & nasal discharge, rebound congestion',
      key='Used as nasal decongestant and ophthalmics (mydriasis); down-reg → rebound congestion; avoid in patients with HTN',
      status='slide', slides=f'{ADR} slides 9, 17–18 (10/6)'),
 dict(sec='adr', page='5', colour='indirect antagonist', drugs=['Cocaine'],
      moa='NE reuptake inhibitor', soa='CNS', adr='HTN, tachycardia, arrythmias, restlessness',
      key='Used with lidocaine to control arrythmias (Na+ channel blocker)', status='slide', slides=f'{ADR} slides 9–10 (10/6; CONFLICT on the lidocaine use)'),
 dict(sec='adr', page='5', colour='indirect antagonist', drugs=['Dextroamphetamine & amphetamine (Adderall)', 'Methylphenidate (Concerta, Ritalin)', 'Lisdexamphetamine (Vyvanse)', 'Dexmethylphenidate (Focalin)'],
      moa='Stimulate pre-synaptic release of NE & DA', soa='CNS', adr='HTN, tachycardia, arrythmias, restlessness, loss of appetite',
      key='Used for ADHD', status='slide', slides=f'{ADR} slides 9, 11–12 (10/6)'),
 dict(sec='adr', page='5', colour='indirect antagonist', drugs=['Phenelzine'],
      moa='Non-selective MAO-A & MAO-B irreversible antagonist (printed “MOA-A & MOA-B”)', soa='CNS', adr='HTN, tachycardia, arrythmias, restlessness',
      key='Inhibits breakdown of NE; serious ADR → HTN crisis due to dietary tyramine', status='slide', slides=f'{ADR} slides 13–15 (10/6)'),
 dict(sec='adr', page='5', colour='indirect antagonist', drugs=['Selegiline', 'Rasagiline'],
      moa='SELECTIVE MAO-B irreversible antagonist', soa='CNS', adr='HTN, tachycardia, arrythmias, restlessness',
      key='Inhibits breakdown of NE; used for depression & Parkinson’s', status='slide', slides=f'{ADR} slides 14–15 (10/6; selegiline only, rasagiline not on a slide)'),
 dict(sec='adr', page='5', colour='antagonist', drugs=['Prazosin', 'Terazosin (Hytrin)', 'Doxazosin (Cardura)', 'Tamsulosin (Flomax) → α1a'],
      moa='SELECTIVE α1 antagonist, reversible', soa='Brain, eye, nose, blood vessels, urethra',
      adr='Headache, blurred vision, orthostatic hypotension → reflex tachycardia, sexual dysfunction',
      key='Used to treat HTN, BPH, and PTSD (prazosin only); decrease preload and afterload (blood vessels)', status='slide', slides=f'{ADR} slides 27–30 (10/6)'),
 dict(sec='adr', page='5–6', colour='antagonist', drugs=['Phenoxybenzamine'],
      moa='Non-selective α1 & α2 antagonist, irreversible; decrease peripheral resistance', soa='Brain, eye, nose, blood vessels, urethra, GI',
      adr='Orthostatic hypotension → reflex tachycardia; GI stimulation (α2 on PNS fiber blocked); headache, miosis',
      key='Can be used for HTN crisis caused by phenelzine (short term control); longer duration of action (irreversible → highest affinity for α1)',
      status='slide', slides=f'{ADR} slides 27 (10/6), 34–38 (10/7)'),
 dict(sec='adr', page='6', colour='antagonist', drugs=['Mirtazapine (Remeron)'],
      moa='NON-SELECTIVE: α2 antagonist, α1 antagonist, muscarinic antagonist, H1 antagonist, 5-HT2a antagonist',
      soa='CNS; enhances release of NE & 5-HT (serotonin); blocks H1 → drowsiness',
      adr='Drowsiness, weight gain, increased cholesterol, xerostomia, constipation, peripheral edema, HTN',
      key='Used for MDD; rare side effect: agranulocytosis; α2’s located in small blood vessels cause vasoconstriction → antagonist will cause vasodilation → peripheral edema',
      status='slide', slides=f'{ADR} slides 21, 27, 31–32 (10/6), 33 (10/7; CONFLICT: edema from α1 block)'),
 dict(sec='adr', page='6', colour='agonist', drugs=['Clonidine (Catapres)', 'Brimonidine (Alphagan P)', 'Tizanidine (Zanaflex)', 'Guanfacine (Intuniv)', 'Dexmedetomidine (Precedex)'],
      moa='α2 agonist', soa='CNS; enhance inhibitory / suppress SNS',
      adr='Sedation, dry mouth, hypotension, bradycardia, sexual dysfunction, depression, constipation (activates GI inhibitory negative feedback pathway → less ACh)',
      key='Hypertensive crisis can occur if taken off drug abruptly due to up-regulation of receptors', status='slide', slides=f'{ADR} slides 21–24, 26 (10/6)'),
 dict(sec='adr', page='6', colour='agonist', drugs=['Dobutamine'],
      moa='β1 agonist', soa='Heart, kidneys, brain',
      adr='Increased heart rate and contractility; tachycardia / arrythmias; increased RAAS; CNS stimulation',
      key='LOW dose: β1 selective; HIGH dose: β1 > β2 > α1; used in patients with systolic dysfunction and congestive heart failure', status='slide', slides=f'{ADR} slides 9, 40–41 (10/7; dose wording list only)'),
 dict(sec='adr', page='6–7', colour='antagonist', drugs=['Metoprolol (Lopressor or Toprol)', 'Atenolol (Tenormin)', 'Nebivolol (Bystolic)'],
      moa='SELECTIVE β1 antagonist (“β1 beta-blockers”, “MAN”)', soa='Heart, kidneys, brain',
      adr='Decreased heart rate and contractility; fatigue / dizziness; bradycardia; decreased RAAS; CNS depression', key='',
      status='slide', slides=f'{ADR} slides 40, 54, 56–59 (10/7)'),
 dict(sec='adr', page='7', colour='agonist', drugs=['Albuterol (Ventolin) – SABA', 'Levalbuterol (Xopenex) – SABA', 'Salmeterol – LABA', 'Formoterol – LABA'],
      moa='β2 agonist', soa='Lungs, vasculature, CNS', adr='Bronchial dilation, vasodilation, excitation', key='',
      status='slide', slides=f'{ADR} slides 9, 42–43 (10/7)'),
 dict(sec='adr', page='7', colour='antagonist', drugs=['Propranolol (Inderal)', 'Pindolol (PARTIAL AGONIST)', 'Timolol (Betimol)'],
      moa='NON-SELECTIVE beta-blockers; β1 & β2 antagonist', soa='Heart, kidneys, brain, lungs, vasculature',
      adr='Decreased heart rate and contractility; fatigue / dizziness; bradycardia; decreased RAAS; CNS depression',
      key='Mask symptoms of hypoglycemia → no nervousness / tremors; propranolol given at low dose for anxiety (target β1 in brain); contraindicated for asthma pts',
      status='slide', slides=f'{ADR} slides 54–59 (10/7; CONFLICT: anxiety via central β2; timolol on slide 54 only)'),
 dict(sec='adr', page='7', colour='antagonist', drugs=['Carvedilol (Coreg)', 'Labetalol (Trandate)'],
      moa='β1 & β2 antagonist, & α1 antagonist', soa='Heart, kidneys, brain, lungs, vasculature',
      adr='Decreased heart rate and contractility; fatigue / dizziness; bradycardia; decreased RAAS; CNS depression',
      key='Mask symptoms of hypoglycemia → no nervousness / tremors; contraindicated for asthma pts', status='slide', slides=f'{ADR} slides 7 (10/6), 54, 59 (10/7)'),
 dict(sec='adr', page='7', colour='agonist', drugs=['Mirabegron'],
      moa='β3 agonist', soa='Bladder', adr='Relief for overactive bladder', key='Less side effects than muscarinic antagonists',
      status='slide', slides=f'{ADR} slides 9, 44 (10/7)'),
 dict(sec='adr', page='8', colour='agonist', drugs=['Epinephrine'],
      moa='β1, β2 agonist (blood vessels)', soa='Heart and vasculature', adr='Adrenergic receptors; SNS activation',
      key='Low dose: β1 & β2; high dose: everything; used for shock (life support) / anaphylaxis; patients must be weaned off due to down regulation of receptors',
      status='slide', slides=f'{ANS} slides 35, 42 (β2 only); {ADR} slides 46–52, 84 (10/7)'),
 dict(sec='adr', page='8', colour='agonist', drugs=['Norepinephrine (Levophed)'],
      moa='α1, β1 agonist', soa='Heart & vasculature', adr='Increase TPR, heart rate, contractility', key='Used for shock (life support)',
      status='slide', slides=f'{ANS} slides 13, 45–47 (CONFLICT: slide adds α2); {ADR} slide 53 (α1, β1; 10/7), slide 84 (α1, α2, β1)'),
 dict(sec='adr', page='8', colour='agonist', drugs=['Isoproterenol'],
      moa='β1, β2 agonist (lungs)', soa='Heart & lungs', adr='Hyperglycemia, palpitations, tachycardia, arrythmias',
      key='Used for asthma (not 1st line), bradycardia, and heart block (AV)', status='slide', slides=f'{ADR} slides 9, 45 (10/7; hyperglycemia list only)'),
 # ---------------- RAAS ----------------
 dict(sec='raas', page='8', colour='antagonist', drugs=['Aliskiren'],
      moa='Selective renin inhibitor; REVERSIBLE antagonist', soa='Blood stream (renin – 1st step in RAAS pathway)',
      adr='Lower TPR, lower aldosterone, decrease sodium and water reabsorption; angioedema, hypotension, cough, headache, diarrhea, skin rash',
      key='Low drug bioavailability but high affinity for renin; renin is the rate limiting enzyme for the RAAS pathway', status='slide',
      slides=f'{RAAS} slides 4, 8, 19, 23–29; transcript 10/8 (CONFLICT: cough and angioedema are ACE-inhibitor effects on slide 19; slide 19 adds hyperkalemia)'),
 dict(sec='raas', page='9', colour='antagonist', drugs=['Captopril', 'Enalapril (Vasotec)', 'Lisinopril (Prinivil)', 'Benazepril (Lotensin)', 'Quinapril (Accupril)', 'Ramipril (Altace)'],
      moa='ACE inhibitor (angiotensin converting enzyme inhibitor); REVERSIBLE antagonists', soa='Blood stream',
      adr='Lower TPR, lower aldosterone, decrease sodium and water reabsorption; dry cough, hyperkalemia, angioedema, first dose hypotension, fetopathic potential',
      key='Primary effect: inhibit ACE (converts Ang I to Ang II & breaks down bradykinin); bonus 1: Ang I → angiotensin 1-7 → AT2 (oppose AT1); bonus 2: increased bradykinin (dilator) → dry cough; most are pro-drugs; 1st line for HTN',
      status='slide', slides=f'{RAAS} slides 4, 9–12, 19, 26, 29; transcript 10/8 (CONFLICT: the angiotensin 1-7 “bonus 1” was not taught; captopril and lisinopril are active, the rest prodrugs)'),
 dict(sec='raas', page='9', colour='antagonist', drugs=['Losartan (Cozaar)', 'Valsartan (Diovan)', 'Olmesartan (Benicar)', 'Telmisartan (Micardis)', 'Irbesartan (Avapro)', 'Medoxomil (printed as its own entry)'],
      moa='ARB (angiotensin II receptor blocker); REVERSIBLE antagonists', soa='Blood stream',
      adr='Lower TPR, lower aldosterone, decrease sodium and water reabsorption; hyperkalemia, angioedema',
      key='Primary effect: block AT1; bonus: increase AT2 activation (oppose AT1); losartan is an active drug that turns into an even more active metabolite; most are pro-drugs; high affinity for AT1',
      status='slide', slides=f'{RAAS} slides 4, 13–14, 18–19, 26–30; transcript 10/8 (CONFLICT: angioedema is listed under ACE inhibitors on slide 19)'),
 dict(sec='raas', page='9–10', colour='antagonist', drugs=['Spironolactone', 'Eplerenone'],
      moa='Potassium-sparing diuretic; mineralocorticoid (MR) receptor antagonist', soa='Kidney → collecting duct of nephron',
      adr='Hyperkalemia, diarrhea, drowsiness; males: gynecomastia & impotence',
      key='Aldosterone antagonists; they bind the same space as aldosterone → fewer Na+/K+ channels and pumps made → less Na+ reabsorption',
      status='slide', slides=f'{RAAS} slides 20–22, 24–25; transcript 10/8 (site: late distal tubule and collecting duct)'),
 dict(sec='raas', page='10', colour='antagonist', drugs=['Metoprolol'],
      moa='Selective β1 blocker', soa='Kidney', adr='Less renin production → no RAAS pathway', key='',
      status='slide', slides=f'{RAAS} slides 7, 24–25, 29; transcript 10/8 (CONFLICT: renin is suppressed, not abolished)'),
]

# --------------------------------------------------------------------------
# Disagreements and gaps (list vs slide).  The slide wins.
# --------------------------------------------------------------------------
CONFLICTS = [  # (drug, list says, slide says, transcript 10/5 says, resolution)
 ('Norepinephrine', 'List page 8: “α1, β1 agonist”.', 'Autonomic Nervous System.pdf slide 13 draws norepinephrine as the neurotransmitter at α1 (blood vessels), α2 (CNS) and β1 (heart, kidney), with β2 “typically not innervated”; slides 45–47: NE acts at α2 in the GI tract (“Inhibition of Ach Release”).', '10/7: “norepinephrine appears to have a higher affinity for the beta ones and the alpha ones, OK, than it does for the beta 2s or the alpha 2s. Although it can bind and activate those receptors.” Adrenergic deck slide 53: binds α1 and β1; slide 84: NE α1, α2, β1.', 'Resolved on 10/7: the item now asks for the highest-affinity receptors (α1 and β1), on which the list, slide 53 and his words agree; α2 is noted. The Exam 1 drug list called it an α1, α2, β1 and β2 agonist.'),
 ('Epinephrine', 'List page 8: “β1, β2 agonist (blood vessels)”, with “Low dose: β1 & β2 / High dose: everything”.', 'Autonomic Nervous System.pdf slides 35 and 42 show epinephrine (adrenal medulla) acting at β2 (bronchial dilation, smooth-muscle vasodilation); the slides say nothing on α receptors for epinephrine. The Exam 1 drug list called it an α1, α2, β1 and β2 agonist.', '10/7: “At low doses, uh, epinephrine has the highest affinity for the beta 1 and the beta 2 receptor … the rank of affinity is gonna be beta one beta choose, alpha one, and then alpha 2.” Adrenergic deck slide 47: β1, β2 at low doses; α1, α2 at high doses (epinephrine reversal).', 'Agrees: keyed with the dose wording (β1 and β2 at low dose; all receptors at high dose), now confirmed by slide 47 and the audio.'),
 ('Varenicline', 'List page 1 ADRs: headache, insomnia, suicidal thoughts, depression, flatulence.', 'PCOL-NMJ_PCOL_2026s_pptx.pdf slide 9: most common GI: nausea (16–40%) & vomiting; CNS: headache, insomnia, depression. No suicidal thoughts or flatulence on the slide; the list omits nausea and vomiting.', 'Names depression and sleeplessness (brain site) and “some GI side effects”: “flatulence is a complaint for the patients. They get a lot of gas.” Nothing on suicidal thoughts.', 'Resolved: the ADR item (DL2-004) keys the slide’s nausea/vomiting, headache, insomnia and depression plus flatulence, which he confirmed. Suicidal thoughts (list only) are not asked.'),
 ('Scopolamine', 'List page 3: “Non-selective muscarinic antagonist (M1, M2, M3)”.', 'PCOL-Cholinergic-26s.pdf slide 17: “Scopolamine — Antagonist to the Muscarinic, Histamine and serotonin receptors”.', '“That one is really non-selective. That not only blocks all the muscarinics, but also histamine and serotonin receptors.”', 'Resolved for the slide: keyed as an antagonist at muscarinic, histamine and serotonin receptors (DL2-035).'),
 ('Solifenacin, darifenacin, trospium', 'List page 4: “Most selective for M3 → least likely to cause anti-DUMBbELSS”.', 'PCOL-Cholinergic-26s.pdf slide 30: “All have the potential to cause anti-DUMBBELSS; xerostomia (dry mouth) and constipation — M3, all musc. antag”; the M3-selective three sit lowest in the “order of drugs with CNS effects (drowsiness, dizziness, & confusion)”: oxybutynin (M1 & M3) > tolterodine, fesoterodine (M1 & M3) > solifenacin, darifenacin, trospium (M3).', 'The more M3-selective drugs act more in the bladder and cause “less of the anti-dumbbells everywhere else”, but “If I give enough of VESIcare, I’m gonna get all the anti-dumbbells.” Oxybutynin (M1 and M3) causes sedation. For the exam: oxybutynin, trospium and solifenacin only.', 'Resolved: both are true by dose. DL2-044 keys oxybutynin as more sedating than solifenacin and rejects “only oxybutynin can cause anti-DUMBBELSS”; darifenacin, tolterodine and fesoterodine are not asked.'),
 ('Succinylcholine (hyperthermia)', 'List page 1 places “hyperthermia” among the ADRs.', 'PCOL-NMJ_PCOL_2026s_pptx.pdf slide 26 places malignant hyperthermia under “Succinylcholine (SCh) DDI”: with inhaled anesthetics (e.g., halothane); abnormal release of Ca++ from skeletal-muscle stores; dantrolene (ryanodine receptor antagonist).', 'Lists hyperthermia among the adverse effects (“patients can get actually hyperthermia. They get too hot”) and separately malignant hyperthermia when combined with an anesthetic “such as halotane”.', 'Resolved: both are keyed. Hyperthermia is an adverse reaction in DL2-007; malignant hyperthermia with inhaled anesthetics is the drug–drug interaction in DL2-009.'),
 ('Curare-like drugs (ADRs)', 'List page 2: “Histamine release, hypotension & tachycardia”; no CNS effect.', 'PCOL-NMJ_PCOL_2026s_pptx.pdf slide 32: respiratory paralysis; tachycardia — pancuronium; allergic reactions: histamine release (bronchial spasms, marked hypotension) — atracurium; *** no CNS effect. Slide 30: histamine release +++ for atracurium, + for the others; pancuronium “+ Block” at autonomic ganglia.', 'Most common: paralysis of the diaphragm; tachycardia “with pancuronium more often than the others”; massive histamine release with atracurium; “more drug dependent”. For Exam 2 he needs only “any karate-like drug is … A competitive, reversible NM antagonist” causing paralysis. In his rocuronium question he also said it “may cause bronchodilation because of the release of histamine”, while the slide and his own earlier sentence give bronchial spasms.', 'Resolved by scope: DL2-012 now asks his rocuronium question and keys paralysis; the drug-specific reactions are teach text only. The bronchodilation/bronchospasm wording is not asked.'),
 ('Galantamine', 'List page 2: “Longer t1/2 than physostigmine”.', 'PCOL-NMJ_PCOL_2026s_pptx.pdf slide 40 groups donepezil, rivastigmine and galantamine under “Reversible with longer duration of action; High affinity for the AChE; lipophilic (cross the BBB)”; slide 39 uses the same “reversible with longer duration of action” heading for physostigmine. No slide compares galantamine with physostigmine.', '“For our exam purpose, I only need you to know rivastigamine and donepezil.” He said nothing on galantamine’s half-life.', 'Resolved by scope: galantamine is not asked (removed from DL2-016 options and teach text); the half-life claim stays list only.'),
 ('Atropine (drowsiness)', 'List page 3 ADRs end with “drowsiness”.', 'PCOL-Cholinergic-26s.pdf slides 19 and 32 give the CNS effect of muscarinic antagonists as “hallucinations, restlessness, & coma” (dose-dependent); drowsiness appears on slide 24 for scopolamine.', 'Atropine’s anti-DUMBBELSS: constipation, cannot urinate, mydriasis, bronchial dilation, cannot cry or sweat, “and you’re gonna go sedated”; at higher doses “mad as a hatter” (hallucination).', 'Resolved for the list: sedation is keyed for atropine in DL2-032 (M1 block in the brain).'),
 ('Echothiophate', 'List page 2: “Organophosphate inhibitor of acetylcholinesterase enzyme” (reversibility not stated).', 'PCOL-NMJ_PCOL_2026s_pptx.pdf slides 42–43: organophosphates form a covalent bond with the enzyme (irreversible) and irreversibly phosphorylate cholinesterases; slide 45 names echothiophate an organophosphate inhibitor.', '“Those are irreversible antagonists to the acetylchonasterase enzyme.” Topical eye drops for glaucoma; miosis, blurred vision, lacrimation, stinging, redness.', 'Resolved: irreversible (slide and transcript).'),
 ('Botulinum toxin', 'List colours it red (antagonist).', 'PCOL-NMJ_PCOL_2026s_pptx.pdf slides 46–50 describe it as preventing ACh release by cleaving SNARE proteins (endopeptidase); no slide calls it a receptor antagonist.', '“Botox is an enzyme that breaks down the snare protein … you can’t release the cetylcholine.” He does not call it an antagonist.', 'Unchanged: mechanism keyed as blocking release; “antagonist” not used as its class.'),
 ('Aclidinium, umeclidinium', 'List page 4: “Muscarinic antagonist … Long-acting muscarinic antagonist (LAMA)”.', 'PCOL-Cholinergic-26s.pdf slide 28: “High affinity for the M3 (reversible, but slow dissociation)”; the LAMA label on the slide is attached to tiotropium only.', '“Those are really long acting”; “a very high affinity, and they’re more selective to the M3s” than ipratropium and tiotropium.', 'Resolved for the list: long acting, high M3 affinity and slow dissociation are keyed (DL2-041).'),
 ('Tiotropium', 'List page 3: “Heart rate not affected because it does not target M2”.', 'PCOL-Cholinergic-26s.pdf slide 28 gives tiotropium as “M1 and M3; LAMA: Long acting (1x/Day)”; slide 10 puts M2 at the AV & SA node. The heart-rate sentence itself is not on a slide.', '“The ipratropium and the tiotropium are less selective”; low bioavailability keeps them in the lungs: “even though they can affect the M2s or the M3s, it’s very likely, unlikely because they don’t get systemic.”', 'Resolved by the transcript against both list and slide: heart rate is spared because tiotropium stays in the lungs (DL2-040, rewritten), not because it lacks M2 affinity. DL2-039 no longer keys receptor profiles; it keys short-acting ipratropium versus long-acting tiotropium.'),
 ('Edrophonium', 'List page 2: “No CNS effects”.', 'PCOL-NMJ_PCOL_2026s_pptx.pdf slide 38 gives short duration, readily reversible, diagnosis of myasthenia gravis; it does not mention CNS effects.', '“For our purpose on the exam, I’m not too worried about” edrophonium (IV, diagnostic, very water soluble, “gonna stay within the blood”). No explicit statement on CNS effects.', 'Resolved by scope: DL2-019 removed; the “no CNS effects” claim is not asked.'),
 ('Nitrates and PDE inhibitors (SOA)', 'List page 4 gives the SOA as “Endothelium of blood vessels (M3)”.', 'PCOL-Adrenergic_PCOL-26s_PTII_pptx.pdf slide 62 names nitroglycerine, nitroprusside and isosorbide dinitrate; slides 67–74 draw M3 on the endothelium → Ca++–calmodulin → NOS → NO → sGC → cGMP in the smooth muscle, with PDE breaking cGMP down; slide 74: “PDE inhibitors increase the potency of NO”. No slide names sildenafil, tadalafil or vardenafil.', '10/7: the nitrates are “nitric oxide donors”; nitroglycerin’s NO “is going to bypass all of this and go straight into the subglonola cyclase” (it does not act through M3). Sildenafil and Cialis named as PDE inhibitors; “I would like for you to tell me on an exam is why it’s bad to take Sadenophil with a nitric oxide donor”.', 'Mechanisms agree. The “(M3)” in the SOA is not keyed for the nitrates (they bypass M3). Items DL2-046 to DL2-048 are checked and quoted (10/7) and released by concept; group-cgmp’s bethanechol distractor was replaced (a muscarinic agonist on endothelial M3 does raise cGMP).'),
 ('Benztropine', 'List page 3: non-selective muscarinic antagonist; CNS; Parkinson’s.', 'PCOL-Cholinergic-26s.pdf slide 25 names benztropine (Parkinson’s patients treated with L-dopa; tremor & rigidity) inside the muscarinic-antagonist section but does not state its receptor selectivity.', '“An analog of atropine called benztropine … used for treatment of Parkinson’s disease”, an adjunct to L-dopa; “more selective to … the M1s in the brain, and it’s gonna have less of those anti-dumbbells”; “about half of the affinity of atropine.”', 'Resolved against the list: benztropine is more M1-selective, not a plain non-selective (M1, M2, M3) antagonist. DL2-037 keys only its site (central nervous system) and carries a note.'),
 ('Cocaine', 'List page 5 key information: “Used with lidocaine to control arrythmias (Na+ channel blocker)”; SOA “CNS”.', 'PCOL-Adrenergic_PCOL-26s_PTII_pptx.pdf slide 10: “Cocaine (Reuptake inhibitor) MOA: NE transporter (NET) antagonist; Increase NE at the synapse; PCOL Effect: Heart, Blood vessels, CNS”. No lidocaine on the slide.', '10/6: cocaine or another powerful vasoconstrictor is added to lidocaine “because the lidocaine can stop your heart. So you want to stay local. So by vasoconstricting those blood vessels, you decrease the bleeding while you’re suturing, and also you prevent the systemic distribution of our drug into the heart.”', 'Resolved against the list: the vasoconstrictor keeps lidocaine away from the heart (preventing arrhythmias); cocaine is not the antiarrhythmic. Use not asked in DL2 (DL2 cocaine item carries a note); L10-022 asks it as low yield. Sites: heart, blood vessels and CNS, not CNS only.'),
 ('Phenylephrine', 'List page 4: “down-reg → rebound congestion”; ADRs HTN, burning & nasal discharge, rebound congestion.', 'PCOL-Adrenergic_PCOL-26s_PTII_pptx.pdf slide 18 ADR: burning, rebound congestion, careful in HTN pts, blurred vision. No down-regulation; no nasal discharge.', '10/6: “burning, blurred vision, uh, you may have rebound congestion ... you don’t use for more than 3 days.” Gives no mechanism for the rebound. On the agonist and the urethra he said “you’re gonna relax the sphincter, which can allow you to urinate” — the opposite of what α1 activation of a sphincter would do; not asked.', 'Rebound congestion keyed without its cause (DL2 item note); blurred vision added from the slide.'),
 ('Selegiline, rasagiline', 'List page 5: both selective MAO-B irreversible antagonists; depression & Parkinson’s.', 'PCOL-Adrenergic_PCOL-26s_PTII_pptx.pdf slide 14: “Selective MAO-B Antagonist; Depression & Parkinson’s; Drug: Selegiline (Low doses); Irreversible antagonist”. Rasagiline is not on a slide.', '10/6: only selegiline (“a better MAO inhibitor, uh, selegiline, which is selective to the MAOB”; no cheese effect).', 'Rasagiline not asked; replaced by selegiline in the indirect-drug select-all.'),
 ('Mirtazapine', 'List page 6: α2, α1, muscarinic, H1 and 5-HT2a antagonist; blocks H1 → drowsiness; ADRs incl. peripheral edema from α2 block in small vessels.', 'PCOL-Adrenergic_PCOL-26s_PTII_pptx.pdf slides 27, 31–32: α2, H1, muscarinic and α1 (no 5-HT2a); “Norepinephrine and 5-HT ⇒ Decrease depression”; H1 and muscarinic → sedation. Slide 33 (not taught 10/6): peripheral edema from “Blockade of alpha 1”, not α2.', '10/6: “this drug blocks histamine and muscarinic type one in the brain ... Sedation”; “it can also have some effects on the alpha 1 as well.” He stopped before slide 33.', 'Mechanism item released (H1 keyed, note added). Slide 33 taught 10/7: “you can get peripheral edema by blocking the alpha-1s”. Resolved against the list: DL2-061 now keys α1 block (note), and is released.'),
 ('Clonidine group', 'List page 6: clonidine, brimonidine, tizanidine, guanfacine, dexmedetomidine: α2 agonists; ADRs incl. constipation “(activates GI inhibitory negative feedback pathway → less Ach)”.', 'PCOL-Adrenergic_PCOL-26s_PTII_pptx.pdf slides 21–24, 26 (clonidine, brimonidine, apraclonidine, tizanidine, guanfacine, dexmedetomidine; ADRs sedation, nightmares, depression, dry mouth, constipation, hypotension, bradycardia, sexual dysfunction, hypertensive crisis on withdrawal from up-regulation).', '10/6: the “-idine” rule; “for our purpose ... we’re gonna focus on clonidine because that’s our prototypical drug.” Constipation: “by suppressing acetylcholine release, we don’t activate the M3s.” The transcript says “hypertension and bradycardia” where the slide says hypotension.', 'Agrees; hypotension keyed (slide). Guanfacine lacks -idine; he called it similar to clonidine.'),
 ('Prazosin group', 'List page 5: prazosin, terazosin, doxazosin, tamsulosin (α1a); uses HTN, BPH, PTSD (prazosin only); ADRs headache, blurred vision, orthostatic hypotension → reflex tachycardia, sexual dysfunction; SOA includes brain.', 'PCOL-Adrenergic_PCOL-26s_PTII_pptx.pdf slides 27–30: selective, reversible α1 antagonist (1000×); uroselective group; BPH: terazosin, doxazosin, tamsulosin & silodosin (α1A and 1D > α1B); ADRs first-dose orthostatic hypotension & syncope (30–90 min), reflex tachycardia (palpitations), dizziness, blurred vision, headache. No PTSD, no sexual dysfunction.', '10/6: “all I need to know if you see a drug with OC is a selective alpha-1 antagonist”; α1A/α1B “just FYI”; sites nose, eye, blood vessels, urethra. The transcript says “first dose orthostatic hypertension” where the slide says hypotension.', 'Agrees on mechanism; hypotension keyed (slide); PTSD and sexual dysfunction (list only) not asked; uroselectivity not asked.'),
 ('Phenoxybenzamine', 'List page 5–6: non-selective α1 & α2 irreversible antagonist; GI stimulation; HTN crisis from phenelzine.', 'PCOL-Adrenergic_PCOL-26s_PTII_pptx.pdf slide 27 lists it as the irreversible, non-selective α1 and α2 antagonist; slides 34–38 (its MOA, uses, ADRs) were not taught on 10/6.', '10/6, answering a student: “phenoxbenzamine is a non-selective alpha 1 and alpha 2 irreversible antagonists ... we’re gonna get a little bit ahead of us, so just wait”.', 'Taught 10/7 (slides 34–38): irreversible (covalent), non-selective α1 and α2; uses pheochromocytoma and the MAO-inhibitor hypertensive crisis; GI stimulation explained by α2 block on the parasympathetic nerve, as on the list. The list’s “highest affinity for α1” is not on a slide, and when a student attributed it to him he said “I don’t recall saying that”; not keyed. In the poll discussion he said phenoxybenzamine “also block[s] the release of norepinephrine”, against slide 36 (“Enhance Norepinephrine Secretion”) and his own key; not used. DL2-058 and DL2-059 released.'),
 ('Dobutamine', 'List page 6: “LOW dose: β1 selective; HIGH dose: β1 > β2 > α1”; used in systolic dysfunction and congestive heart failure.', 'PCOL-Adrenergic_PCOL-26s_PTII_pptx.pdf slide 40: selective agonist (β1); slide 41: β agonist of choice for short-term treatment of cardiac decompensation; + inotropic action and increased HR; tolerance limits long-term use; major ADR tachycardia & arrhythmias. No dose wording.', '10/7: “a selective beta1 ago agonist, such as dobutamine. This is an IV drug”; tolerance through down-regulation; long-term use raises mortality.', 'Keyed as the selective β1 agonist (slide 40); the dose wording is list only and was removed from the stem of DL2-065.'),
 ('β2 agonists (SABA / LABA)', 'List page 7: albuterol, levalbuterol (SABA); salmeterol, formoterol (LABA); β2 agonist.', 'PCOL-Adrenergic_PCOL-26s_PTII_pptx.pdf slide 43: SABA (2–6 hrs) albuterol, levalbuterol, terbutaline; LABA (12 hrs or more) salmeterol, formoterol, arformoterol, indacaterol, olodaterol.', '10/7: “If you know that a terol is a beta2 agonist, that’s good for me. It doesn’t matter if it’s short acting or long acting.” He also called albuterol a partial agonist and salmeterol and formoterol full agonists (not on the slide or list).', 'Resolved by scope: DL2-068 rewritten from “which are LABA?” to “which are β2 agonists?”; partial versus full agonism not asked.'),
 ('Propranolol (anxiety)', 'List page 7: “propranolol given at low dose for anxiety (target β1 in brain)”.', 'PCOL-Adrenergic_PCOL-26s_PTII_pptx.pdf slides 56–57: β blockers reduce CNS sympathetic output (slide 57 adds α2 with “-+”). No receptor named for anxiety.', '10/7: “the beta 2s in the brain are involving the positive feedback … So by blocking those beta 2 receptors in the CNS, we’re going to have less sympathetic output. And thus decrease your anxiety”.', 'Resolved against the list: the anxiety effect is through central β2, not β1 (L11-043). Not asked in DL2 (DL2-070 note).'),
 ('Non-selective β blockers (timolol)', 'List page 7: propranolol, pindolol, timolol, β1 & β2 antagonists; contraindicated in asthma; mask hypoglycemia.', 'PCOL-Adrenergic_PCOL-26s_PTII_pptx.pdf slide 54: non-subtype selective (1st generation, β1 & β2): nadolol, penbutolol, pindolol (PA), propranolol, timolol; slide 59: careful in reactive airway disease (non-selective) and insulin-dependent diabetes (mask hypoglycemia).', '10/7: the β blockers to know are propranolol (prototype), pindolol, metoprolol, atenolol, nebivolol (“MAN”), carvedilol and labetalol; timolol was not named. All β blockers mask the tachycardia of hypoglycemia; non-selective ones also mask tremor and nervousness.', 'Timolol kept where the slide supports it (non-selective, asthma); the hypoglycemia part of DL2-072 was dropped from the stem because he applies it (tachycardia) to every β blocker.'),
 ('Isoproterenol (hyperglycemia)', 'List page 8 ADRs: hyperglycemia, palpitations, tachycardia, arrythmias.', 'PCOL-Adrenergic_PCOL-26s_PTII_pptx.pdf slide 45: equal affinity for β1 and β2; ADR palpitations, tachycardia and cardiac ischemia; uses severe bradycardia or heart block. No hyperglycemia.', '10/7: “iso equal”; replaced by albuterol for asthma because of “the palpitation and tachycardia and arrhythmias”. Nothing on blood glucose.', 'Hyperglycemia not keyed (removed from the DL2-078 stem).'),
 ('Medoxomil', 'List page 9 prints “Medoxomil” as its own line in the ARB group.', 'PCOL-RAAS_26s.pdf slide 4 prints “Olmesartan Medoxomil”: medoxomil is part of olmesartan’s name, not a separate drug.', '10/8: names losartan and valsartan; “It doesn’t matter what sartan you have.”', 'Resolved by the slide: not a separate drug; not asked.'),
 ('Aliskiren (adverse reactions)', 'List page 8: “angioedema, hypotension, cough, headache, diarrhea, skin rash”; no hyperkalemia.', 'PCOL-RAAS_26s.pdf slide 19 “Adverse Effects (Ri, ACEi & ARBs)”: hyperkalemia (renal compromised pts), “First-Dose” hypotension, fetopathic potential; dry cough and angioedema only under “ACEi”.', '10/8: “all three can cause hyperkalemia”; hyperkalemia poll keyed “E, all the above … the ACEs, the ARBs, and the RAIN inhibitors can also cause hyperkalemia”; dry cough “is more with the ACEs than you would get with the ARBs or the RAI inhibitors”. Headache, diarrhea and skin rash were not mentioned.', 'Resolved against the list: aliskiren is keyed with hyperkalemia (DL2-087); cough and angioedema are keyed as ACE-inhibitor (bradykinin) effects; headache, diarrhea and skin rash are list only and not asked.'),
 ('ACE inhibitors (key information)', 'List page 9: “bonus 1: Ang I → angiotensin 1-7 → AT2 (oppose AT1)”; “most are pro-drugs”.', 'PCOL-RAAS_26s.pdf slides 9, 12: primary effect, inhibit conversion of Ang I to Ang II; second effect, more bradykinin (= ↑ prostaglandins). No angiotensin 1-7. Slide 11: captopril and lisinopril active, the other eight prodrugs.', '10/8: “Remember, primary effect is to block the ACE enzyme and decrease angiotensin 2. Secondary effect, increase the levels of bradykinin”; nothing on angiotensin 1-7. “captopril and lisinopril, they are the active ... everybody else is a pro-drug ... for our purpose over here, all we need to know is the mechanism of action”.', 'Angiotensin 1-7 not asked (not taught). Prodrug status not keyed in DL2 (lisinopril, the item’s drug, is active).'),
 ('ARBs (angioedema)', 'List page 9: ARB ADRs “hyperkalemia, angioedema”.', 'PCOL-RAAS_26s.pdf slide 19 lists angioedema under ACEi only (bradykinin); hyperkalemia, first-dose hypotension and fetopathic potential for Ri, ACEi and ARBs.', '10/8: angioedema is one of “two side effects that seem to be more common associated with [ACE inhibitors] because of the bradykinin”; “if you have angioedema to the ace, you can try the ARB. Because there’s no cross ... class effect.”', 'Resolved against the list: DL2-085 now keys dry cough and angioedema as the ACE-inhibitor effects (more common than with ARBs).'),
 ('Losartan (metabolite)', 'List page 9: “losartan is an active drug that turns into an even more active metabolite; most are pro-drugs”.', 'PCOL-RAAS_26s.pdf slide 13: candesartan, olmesartan marked “Prodrugs”; valsartan “Active”; losartan “Active, but EXP3174”; slide 14: 14% of an oral dose converted to EXP 3174.', '10/8: “losartan is active, but one of its metabolites is also active ... the metabolite that XXP 3174 has a greater affinity than losartan does”. One garbled sentence (“Losartan is a prodrug and is the most powerful of them all”) appears to be about candesartan. “I don’t care if you know which one is the most potent.”', 'Agrees with the list on losartan; potency and prodrug status not asked in DL2.'),
 ('Metoprolol (renin)', 'List page 10: “Less renin production → no RAAS pathway”.', 'PCOL-RAAS_26s.pdf slides 7, 24–25: β1 on the juxtaglomerular cells is one of three controls of renin release (with the macula densa and the intrarenal baroreceptor).', '10/8: “by blocking the beta ones in the kidney, you’re also gonna decrease renin production, right? You’re not gonna abolish because you you have the sodium component and the, the barrel receptor component, but you can suppress it.”', 'Resolved against the list: renin is suppressed, not abolished (DL2-088).'),
 ('Spironolactone, eplerenone (SOA)', 'List page 9–10: “Kidney → collecting duct of nephron”.', 'PCOL-RAAS_26s.pdf slide 21: site of action “Late distal tubule and collecting duct”; slide 22: gynecomastia & impotence “Not with Eplerenone”.', '10/8: eplerenone is “the most selective MR in the kidney”, so no breast growth in men; GI effects common to both.', 'Agrees; DL2-086 adds the late distal tubule and the eplerenone difference.'),
 ('Muscarinic agonists (blood pressure)', 'List page 2–3: muscarinic agonist ADRs given as DUMBBELSS.', 'PCOL-Cholinergic-26s.pdf slide 13 lists the organ effects of muscarinic agonists.', '“They may get hypertension due to the release of nitric oxide, which is a vasodilator, so that’s a little bit of an exception to the rule” — “hypertension” beside “vasodilator” looks like a transcription or speaking slip.', 'Uncertain: blood pressure is not asked for the muscarinic agonists.'),
]

# --------------------------------------------------------------------------
# Questions
# --------------------------------------------------------------------------
HELD = set()   # sections without slides + transcript are held here (all Exam 2 sections now taught)
# Adrenergic deck taught 10/6 through slide 32 (mirtazapine).  Released by concept;
# every other adrenergic concept stays held (β drugs, catecholamines, phenoxybenzamine,
# mirtazapine's adverse reactions) until the slides that teach it have audio.
ADR_RELEASED = {'moa-phenylephrine', 'adr-phenylephrine', 'moa-cocaine', 'moa-amphetamine', 'phenelzine',
                'mao-tell', 'group-indirect-reuptake-release', 'moa-prazosin', 'adr-alpha1-block', 'mirtazapine',
                'moa-clonidine', 'clonidine-withdrawal', 'adr-alpha2-agonist', 'group-alpha-block'}
SUBS = [('nmj', 'Neuromuscular drugs', 'pages 1–2'), ('chol', 'Cholinergic drugs', 'pages 2–4'),
        ('adr', 'Adrenergic drugs', 'pages 4–8'), ('raas', 'RAAS drugs', 'pages 8–10'), ('no', 'Nitric oxide and cGMP drugs', 'page 4')]
qs = []
def add(sub, concept, stem, opts, teach, quote, cite_, multi=False, note=None, dupOf=None, tags=None):
    q = dict(id=f'DL2-{len(qs)+1:03d}', lecture='DL2', prof='Gottlieb', tier='new', topic='DL2', sub=sub,
             skill='drug', concept=concept, tags=['drug-list'] + (tags or []) + (['list'] if multi else []),
             source='slide')   # no figure: the Exam 1 'classes' figure does not fit an Exam 2 drug
    if multi:
        q['multi'] = True
        if not stem.endswith('Select all that apply.'):
            stem += ' Select all that apply.'
    q['stem'] = stem
    q['options'] = [{'t': t, 'correct': c, 'why': w} for t, c, w in opts]
    q['teach'] = teach
    q['quote'] = quote
    q['cite'] = cite_
    if note: q['note'] = note
    if dupOf: q['dupOf'] = dupOf
    qs.append(q)
    return q['id']

R, W = True, False

# ======================= NEUROMUSCULAR (nmj) =======================
add('nmj', 'moa-acetylcholine-nic',
 'Acetylcholine acts at the neuromuscular junction as which of the following?',
 [('A depolarizing direct agonist', R, 'Acetylcholine opens the muscle nicotinic (Nm) channel and depolarizes the end plate; it is listed with succinylcholine as a depolarizing agent.'),
  ('A non-depolarizing competitive antagonist', W, 'That is the curare-like drugs (rocuronium, vecuronium, pancuronium), which stop the channel from opening.'),
  ('An indirect antagonist of acetylcholinesterase', W, 'That is neostigmine, pyridostigmine and the other cholinesterase inhibitors; they raise acetylcholine rather than being it.'),
  ('An inhibitor of acetylcholine release', W, 'That is botulinum toxin, which acts on the presynaptic terminal.'),
  ('A partial agonist at α4β2 receptors', W, 'That is varenicline, at the neuronal nicotinic (Nn) receptor in the brain.')],
 'The neuromuscular junction drugs split into direct and indirect. Direct drugs bind the muscle nicotinic (Nm) receptor: depolarizing agents are agonists (acetylcholine and succinylcholine); non-depolarizing agents are competitive antagonists (curare-like drugs). Indirect drugs block acetylcholinesterase and raise synaptic acetylcholine.',
 'Direct => Binding to the NM. Depolarizing agents Direct Agonist (Acetylcholine & Succinylcholine). Non-depolarizing agents Direct Antagonism (Curare like drugs)',
 cite(1, (NMJ, '12')))

add('nmj', 'moa-varenicline',
 'Which of the following describes the mechanism of action of varenicline?',
 [('Partial agonist at α4β2 neuronal nicotinic (Nn) receptors', R, 'Varenicline is a selective partial agonist at the central α4β2 Nn receptor, with high affinity.'),
  ('Full agonist at muscle nicotinic (Nm) receptors', W, 'A full agonist at Nm that depolarizes the end plate is succinylcholine (and acetylcholine).'),
  ('Competitive antagonist at muscle nicotinic (Nm) receptors', W, 'That is the curare-like (non-depolarizing) drugs, which block Nm at skeletal muscle and paralyze; varenicline partly activates brain Nn.'),
  ('Reversible inhibitor of acetylcholinesterase', W, 'That is physostigmine, neostigmine and the other cholinesterase inhibitors (indirect); varenicline binds the receptor itself.')],
 'Varenicline binds the α4β2 neuronal nicotinic (Nn) receptor in the central nervous system with high affinity and activates it only partially. That decreases craving and withdrawal and blunts the effect of nicotine, so it is used for smoking cessation.',
 'Varenicline (Chantix) => Selective partial agonist α4β2 NN receptors. MOA: High affinity and Partial Agonist at the α4/β2 central nicotinic (NN) receptor; Decrease craving and withdrawal; Blunt nicotine effect',
 cite(1, (NMJ, '7–8')), dupOf='PE2-087')

add('nmj', 'soa-varenicline',
 'Which of the following describes the site of action of varenicline?',
 [('Neuronal nicotinic (Nn) receptors in the brain', R, 'Neuronal means the brain: varenicline acts on α4β2 Nn receptors in the central nervous system.'),
  ('Muscle nicotinic (Nm) receptors at the neuromuscular junction', W, 'That is the site of succinylcholine and the curare-like drugs; varenicline is selective for brain α4β2 Nn and leaves Nm alone.'),
  ('M3 receptors in the ciliary muscle of the eye', W, 'That is where echothiophate’s extra acetylcholine acts; varenicline is nicotinic, not muscarinic.'),
  ('The presynaptic terminal of motor neurons', W, 'That is the site of botulinum toxin, which prevents acetylcholine release.')],
 'Varenicline’s site of action is the central nervous system. Its receptor there is the α4β2 neuronal nicotinic (Nn) receptor; the muscle nicotinic (Nm) receptor at the neuromuscular junction is a different receptor.',
 'SOA: CNS',
 cite(1, (NMJ, '8')))

add('nmj', 'adr-varenicline',
 'Varenicline is most likely to cause which of the following?',
 [('Nausea and vomiting', R, 'Varenicline acts on α4β2 Nn receptors in the brain, and nausea is its most common gastrointestinal complaint (16–40%); vomiting goes with it.'),
  ('Headache', R, 'Its site of action is the brain (α4β2 Nn), so central effects such as headache occur.'),
  ('Insomnia', R, 'It activates brain Nn receptors (partial agonist), so patients may be unable to sleep.'),
  ('Depression', R, 'Its site of action is the brain: a partial agonist at α4β2 Nn suppresses the nicotinic system there, which he ties to depression in some patients.'),
  ('Flatulence', R, 'A gastrointestinal complaint: patients “get a lot of gas”.'),
  ('Hyperkalemia', W, 'Hyperkalemia is a succinylcholine adverse reaction (muscle cells lose K+).'),
  ('Histamine release with hypotension', W, 'That is a curare-like drug adverse reaction (most with atracurium).')],
 'Varenicline acts in the brain, so its side effects include central nervous system effects (headache, insomnia, depression); it is a partial agonist, so it still activates the receptor somewhat. Its gastrointestinal side effects are nausea and vomiting (most common) and flatulence. The drug list also warns of mood and behavioral changes.',
 'Side Effects. Most common: GI: Nausea (16-40%) & Vomiting. CNS: Headache, Insomnia, Depression',
 cite(1, (NMJ, '9')), multi=True,
 note='The drug list gives headache, insomnia, suicidal thoughts, depression and flatulence and does not list nausea; the slide lists nausea and vomiting as the most common and does not list suicidal thoughts or flatulence. On 10/5 he added flatulence (“I don’t think if I listed for you guys, but flatulence is a complaint”), so flatulence is keyed with the slide’s effects; suicidal thoughts are not asked.')

add('nmj', 'moa-succinylcholine',
 'Which of the following describes the mechanism of action of succinylcholine?',
 [('Depolarizing agonist at muscle nicotinic (Nm) receptors', R, 'Succinylcholine opens the nicotinic channel and depolarizes the motor end plate: a depolarizing agent.'),
  ('Competitive antagonist at muscle nicotinic (Nm) receptors', W, 'That is the non-depolarizing (curare-like) drugs, which keep the channel shut; succinylcholine opens it.'),
  ('Partial agonist at neuronal nicotinic (Nn) receptors', W, 'That is varenicline, in the brain; succinylcholine acts on Nm at the neuromuscular junction.'),
  ('Organophosphate inhibitor of acetylcholinesterase', W, 'That is echothiophate, which acts on the enzyme; succinylcholine binds the Nm receptor directly.')],
 'Succinylcholine resembles two acetylcholine molecules joined at the alkyl ends. It is an agonist: it opens the nicotinic channel at the neuromuscular junction, but it is not metabolized effectively at the synapse, so the end plate stays depolarized and the muscle is paralyzed.',
 'Depolarize at the NMJ — Depolarizing Agent. Succinylcholine = Open nicotinic ion channels — Agonist',
 cite(1, (NMJ, '19–20')))

add('nmj', 'phase-succinylcholine',
 'Which statement about succinylcholine’s Phase I and Phase II block is CORRECT?',
 [('Phase I keeps the end plate depolarized; Phase II blocks the channel', R, 'Phase I: prolonged depolarization (no repolarization). Phase II: channel blockade prevents movement of Na+/K+ and prolongs the paralysis.'),
  ('Phase I blocks the channel; Phase II keeps the end plate depolarized', W, 'Reversed: succinylcholine first opens every channel and holds the end plate depolarized; the channel block comes later, with prolonged exposure.'),
  ('Both phases are competitive block at the acetylcholine binding site', W, 'Competitive block at the binding site is how curare-like drugs act; succinylcholine is an agonist.'),
  ('Phase II is produced by inhibition of acetylcholinesterase', W, 'Cholinesterase inhibition is the indirect mechanism of drugs such as neostigmine.')],
 'In Phase I succinylcholine opens the channel and, because it is not metabolized effectively at the synapse, keeps the motor end plate depolarized; contraction needs end-plate repolarization (“repriming”), so the muscle is paralyzed. In Phase II the channel is blocked, which prevents movement of Na+ and K+ and prolongs the paralysis.',
 'Phase I block (depolarizing): It is an agonist, open the channel, but it cause depolarization of the motor end plate because succinylcholine is not metabolized effectively at the synapse … Phase II block: Channel blockade prevent movement of Na+/K+ and prolongs the paralysis',
 cite(1, (NMJ, '24')))

sch_adr = add('nmj', 'adr-succinylcholine',
 'Succinylcholine is most likely to cause which of the following adverse drug reactions?',
 [('Hyperkalemia', R, 'With every Nm channel held open, the muscle cells lose K+ (and gain Ca++ and Na+), so plasma K+ rises.'),
  ('Hypertension and arrhythmias', R, 'At higher or prolonged doses it opens ganglionic Nn receptors, driving both divisions: hypertension, and arrhythmias as both divisions act on the heart at once.'),
  ('Post-operative muscle pain (myalgia)', R, 'Caused by unsynchronized contractions.'),
  ('Hyperthermia', R, 'The muscle fibers keep contracting out of sync, and the patient gets too hot.'),
  ('Histamine release with marked hypotension', W, 'Histamine release with hypotension is an adverse reaction of the curare-like antagonists (atracurium most); succinylcholine is an Nm agonist and does not release histamine.'),
  ('Miosis and lacrimation', W, 'Those come from extra acetylcholine at eye M3 (echothiophate); succinylcholine acts on nicotinic receptors.'),
  ('Insomnia and depression', W, 'Those are varenicline reactions, from its action on brain α4β2 Nn; succinylcholine acts at the neuromuscular junction and ganglia.')],
 'Succinylcholine’s adverse reactions are hyperkalemia (muscle cells lose K+), hypertension and arrhythmias, post-operative muscle pain and hyperthermia from unsynchronized contractions. It is avoided in renal-deficient and dehydrated patients.',
 'Succinylcholine (SCh) ADRs: Hyperkalemia — Muscle cell loss of K+ & gain of Ca++, & Na+; Cardiovascular — Hypertension & Arrhythmias; Post-operative muscle pain — Myalgia; Unsynchronized contractions',
 cite(1, (NMJ, '25')), multi=True)

add('nmj', 'soa-succinylcholine',
 'Besides the muscle nicotinic (Nm) receptor at the neuromuscular junction, at increased doses succinylcholine can also stimulate which site?',
 [('Autonomic ganglia, and thus the PNS and SNS', R, 'At increased doses succinylcholine stimulates ganglia, and thus the parasympathetic (PNS) and sympathetic (SNS) nervous systems.'),
  ('Muscarinic M3 receptors in the bladder', W, 'M3 in the bladder is the site of the overactive-bladder antagonists (oxybutynin and others).'),
  ('The presynaptic terminal, blocking acetylcholine release', W, 'Blocking release at the presynaptic terminal is botulinum toxin.'),
  ('α4β2 receptors in the brain', W, 'That is varenicline’s site; the extra site succinylcholine reaches is the Nn receptor of the autonomic ganglia.')],
 'Succinylcholine’s main site is the muscle nicotinic (Nm) receptor at the neuromuscular junction. At increased doses it also stimulates the autonomic ganglia, where neuronal nicotinic (Nn) receptors activate the postganglionic neurons of the parasympathetic nervous system (PNS) and sympathetic nervous system (SNS).',
 'SCh will stimulate ganglia and thus PNS & SNS — ↑ Doses',
 cite(1, (NMJ, '20')))

add('nmj', 'ddi-succinylcholine',
 'A patient receives succinylcholine together with an inhaled anesthetic such as halothane. Which reaction is this combination associated with?',
  [('Malignant hyperthermia', R, 'Succinylcholine holds the Nm channel open, and with halothane on board the skeletal muscle releases Ca++ abnormally from its stores; the unsynchronized contraction makes heat and the body temperature climbs. Dantrolene blocks the ryanodine receptor and lowers that Ca++.'),
  ('Histamine release and bronchial spasm', W, 'Histamine release with bronchial spasm is an adverse reaction of the curare-like drugs (atracurium most); it involves mast cells, not skeletal-muscle Ca++, and needs no anesthetic.'),
  ('Hypertensive crisis from dietary tyramine', W, 'That is phenelzine (a monoamine oxidase inhibitor) with tyramine; it involves norepinephrine, not skeletal-muscle Ca++.'),
  ('Rebound nasal congestion', W, 'That is overuse of phenylephrine, an α1 agonist in the nose; it has nothing to do with skeletal muscle.')],
 'With inhaled anesthetics, succinylcholine is associated with malignant hyperthermia: abnormal release of Ca++ from stores in skeletal muscle and heat production by skeletal muscle. Dantrolene is an antagonist at the ryanodine receptor and lowers intracellular Ca++.',
 'Succinylcholine (SCh) DDI: Inhaled anesthetics (e.g., halothane) — Malignant hyperthermia. Caused by: Abnormal release of Ca++ from stores in skeletal muscle; Skeletal muscle heat production. Dantrolene — Antagonist to the Ryanodine receptor',
 cite(1, (NMJ, '26')),
 note='The drug list places hyperthermia among succinylcholine’s adverse reactions; the slide places malignant hyperthermia under drug–drug interactions with inhaled anesthetics. On 10/5 he gave both: hyperthermia as an adverse reaction (unsynchronized contraction) and malignant hyperthermia when it is combined with an anesthetic such as halothane. This item keys the interaction.')

add('nmj', 'moa-curare',
 'Which of the following describes the mechanism of action of rocuronium?',
 [('Competitive antagonist at muscle nicotinic (Nm) receptors', R, 'Rocuronium is a curare-like, non-depolarizing agent: it binds the acetylcholine site and stops the channel from opening.'),
  ('Depolarizing agonist at muscle nicotinic (Nm) receptors', W, 'That is succinylcholine, which opens the channel; rocuronium (a “cur” drug) keeps it shut.'),
  ('Inhibitor of acetylcholinesterase at the neuromuscular junction', W, 'That is neostigmine and pyridostigmine, which reverse curare-like drugs.'),
  ('Cleavage of SNARE proteins in the presynaptic terminal', W, 'That is botulinum toxin, which stops acetylcholine release before the receptor; rocuronium acts at the receptor.')],
 'The curare-like (non-depolarizing) drugs — tubocurarine (prototype), mivacurium, vecuronium, rocuronium, pancuronium — are direct competitive antagonists. They bind the acetylcholine binding site on the muscle nicotinic (Nm) receptor without opening it; acetylcholine is needed for muscle contraction, so the muscle is paralyzed.',
 'Non-depolarizing = Stop the nicotinic ion channels from opening — Competitive Antagonist (Curare (prototype), Mivacurium, Vecuronium, Rocuronium, Pancuronium)',
 cite(2, (NMJ, '19, 27')))

add('nmj', 'group-nondepolarizing',
 'Which drugs are non-depolarizing neuromuscular blocking agents?',
 [('Vecuronium', R, '“cur” in the name: a curare-like, competitive Nm antagonist that keeps the channel from opening.'),
  ('Rocuronium', R, '“cur” in the name: a curare-like, competitive, reversible Nm antagonist.'),
  ('Pancuronium', R, '“cur” in the name: a curare-like, competitive Nm antagonist (tachycardia is its own side effect).'),
  ('Mivacurium', R, '“cur” in the name: a curare-like, competitive Nm antagonist.'),
  ('Succinylcholine', W, 'Succinylcholine is the depolarizing agent (an agonist).'),
  ('Neostigmine', W, 'Neostigmine is a cholinesterase inhibitor; it reverses curare-like drugs.'),
  ('Varenicline', W, 'Varenicline is a partial agonist at α4β2 neuronal nicotinic (Nn) receptors in the brain; it does not paralyze.')],
 'Both drug types cause paralysis. Depolarizing: succinylcholine (agonist, opens nicotinic channels). Non-depolarizing: curare (prototype), mivacurium, vecuronium, rocuronium and pancuronium (competitive antagonists, stop the nicotinic channels from opening). A drug with “cur” in the middle of its name is curare-like: a competitive, reversible muscle nicotinic (Nm) antagonist.',
 'Depolarizing: Succinylcholine. Non-depolarizing: Curare (prototype), Mivacurium, Vecuronium, Rocuronium, Pancuronium',
 cite(2, (NMJ, '19')), multi=True)

add('nmj', 'adr-curare',
 'A patient is administered rocuronium. Which of the following is most likely to occur?',
 [('Paralysis', R, 'Rocuronium blocks the muscle nicotinic (Nm) receptor, so paralysis occurs every time; it is what the drug is used for.'),
  ('Diarrhea', W, 'Gut motility is driven through muscarinic receptors; rocuronium blocks only the muscle nicotinic (Nm) receptor.'),
  ('Vasoconstriction', W, 'Blood vessels respond through adrenergic (sympathetic) receptors; rocuronium blocks the muscle nicotinic (Nm) receptor.'),
  ('Sedation', W, 'Curare-like drugs do not cross the blood–brain barrier and do not put the patient to sleep.')],
 'Rocuronium is a curare-like drug: a competitive, reversible muscle nicotinic (Nm) antagonist, so paralysis always occurs. The other adverse reactions depend on the drug: paralysis of the diaphragm (respiratory paralysis), tachycardia more often with pancuronium, and massive histamine release with atracurium. They have no central nervous system (CNS) effect.',
 'Curare Like-Drugs ADRs: Respiratory paralysis; Tachycardia — Pancuronium; Allergic reactions — Histamine release - Bronchial spasms - Marked Hypotension — Atracurium. *** No CNS Effect',
 cite(2, (NMJ, '27, 30, 32')),
 note='The drug list gives histamine release, hypotension and tachycardia and omits respiratory paralysis; the slide lists respiratory paralysis first, ties tachycardia to pancuronium and histamine release mainly to atracurium (not on the list). On 10/5 he called these drug-dependent and said that for Exam 2 he needs only that any curare-like drug is a competitive, reversible Nm antagonist that causes paralysis, so this item keys paralysis (his in-class question on rocuronium).')

add('nmj', 'cns-curare',
 'Which statement about the curare-like drugs (for example vecuronium) is CORRECT?',
 [('They have no central nervous system effect', R, 'They do not cross the blood–brain barrier: no effect on memory or sleep; they only paralyze.'),
  ('They cross the blood–brain barrier and cause sedation', W, 'They stay out of the brain, so they paralyze without sedating; an anesthetic is given for sleep.'),
  ('They are agonists that keep the end plate depolarized', W, 'That is succinylcholine, the depolarizing agonist; the curare-like drugs keep the channel shut.'),
  ('They raise acetylcholine levels at the synapse', W, 'Raising acetylcholine is what the cholinesterase inhibitors do, and it reverses the curare-like drugs.')],
 'The curare-like drugs act only at the neuromuscular junction, where they block the muscle nicotinic (Nm) receptor competitively. They have no central nervous system effect, so a paralyzed patient is not sedated by them; they are used as an adjuvant in surgical anesthesia, not as an anesthetic.',
 '*** No CNS Effect. Used as an adjuvant in surgical anesthesia to obtain relaxation of skeletal muscle (Not as anesthetic)',
 cite(2, (NMJ, '27, 32')))

add('nmj', 'physostigmine',
 'Which statement about physostigmine is CORRECT?',
 [('It crosses the blood–brain barrier', R, 'Physostigmine is a tertiary amine and readily penetrates the central nervous system.'),
  ('It is a quaternary amine that stays out of the brain', W, 'That describes pyridostigmine and neostigmine: quaternary amines stay out of the brain, while physostigmine, a tertiary amine, gets in.'),
  ('It irreversibly phosphorylates acetylcholinesterase', W, 'That is the organophosphates (echothiophate, parathion, sarin).'),
  ('It is a muscarinic receptor antagonist', W, 'Physostigmine inhibits acetylcholinesterase; atropine is the muscarinic antagonist.')],
 'Physostigmine is a reversible acetylcholinesterase inhibitor with a longer duration of action. As a tertiary amine it readily penetrates the central nervous system, so it acts in the brain and the periphery, and it is the drug of choice for poisoning by anti-muscarinic agents such as atropine.',
 'Physostigmine (Antilirium): Tertiary amine and readily Penetrate the CNS. Drug of choice for treating poisoning due to anti-muscarinic agents (e.g., atropine)',
 cite(1, (NMJ, '39')))

add('nmj', 'physostigmine-use',
 'A patient is poisoned with atropine. Which cholinesterase inhibitor is the drug of choice?',
 [('Physostigmine', R, 'Drug of choice for poisoning by anti-muscarinic agents such as atropine; it reaches the central nervous system.'),
  ('Neostigmine', W, 'Neostigmine does not cross the blood–brain barrier; its uses are myasthenia gravis and curare reversal.'),
  ('Pyridostigmine', W, 'Pyridostigmine does not cross the blood–brain barrier; it stays in the periphery.'),
  ('Echothiophate', W, 'Echothiophate is an organophosphate: it phosphorylates acetylcholinesterase irreversibly and is used only as eye drops for glaucoma. An antidote must raise acetylcholine just enough and then wear off as the atropine does; a covalent, irreversible block cannot be titrated, and eye drops do not reach the brain where atropine acts.')],
 'Atropine blocks muscarinic receptors in the brain and periphery. Physostigmine raises acetylcholine by inhibiting acetylcholinesterase and, as a tertiary amine, reaches the central nervous system too, so it is the drug of choice for anti-muscarinic poisoning.',
 'Drug of choice for treating poisoning due to anti-muscarinic agents (e.g., atropine)',
 cite(1, (NMJ, '39')), tags=['use'])

add('nmj', 'bbb-ache',
 'Which acetylcholinesterase inhibitors cross the blood–brain barrier?',
 [('Physostigmine', R, 'Tertiary amine; readily penetrates the central nervous system.'),
  ('Donepezil', R, 'Lipophilic; crosses the blood–brain barrier (Alzheimer’s disease).'),
  ('Rivastigmine', R, 'Lipophilic; crosses the blood–brain barrier (Alzheimer’s disease).'),
  ('Neostigmine', W, 'Quaternary amine; does NOT cross the blood–brain barrier.'),
  ('Pyridostigmine', W, 'Quaternary amine; does NOT cross the blood–brain barrier.')],
 'Physostigmine (tertiary amine) and the Alzheimer’s drugs donepezil and rivastigmine (very lipid soluble) cross the blood–brain barrier. Pyridostigmine and neostigmine are quaternary amines and do not, so they act at the neuromuscular junction without central effects.',
 'Physostigmine: Tertiary amine and readily Penetrate the CNS. PyriDOstigmine & Neostigmine: Quaternary amine and DO NOT cross the BBB. Donepezil, Rivastigmine and Galantamine: Lipophilic (Cross the BBB)',
 cite('1–2', (NMJ, '39–40')), multi=True)

add('nmj', 'neostigmine',
 'Which statement about neostigmine and pyridostigmine is CORRECT?',
 [('They do not cross the blood–brain barrier', R, 'They are quaternary amines and do NOT cross the blood–brain barrier, so their site of action is the neuromuscular junction.'),
  ('They are the drugs of choice for atropine poisoning', W, 'The antidote for atropine poisoning must reach the brain, where atropine blocks M1; physostigmine, a tertiary amine, does, and these quaternary amines do not.'),
  ('They are used for early Alzheimer’s disease', W, 'That is donepezil and rivastigmine, which cross the blood–brain barrier.'),
  ('They block the muscle nicotinic receptor directly', W, 'They inhibit acetylcholinesterase (indirect); direct block of Nm is the curare-like drugs.')],
 'Pyridostigmine and neostigmine are reversible acetylcholinesterase inhibitors with a longer duration of action. They are quaternary amines that do not cross the blood–brain barrier, so they act at the neuromuscular junction: they treat myasthenia gravis and reverse curare-like overdose.',
 'PyriDOstigmine (Mestinon) & Neostigmine (Prostigmin): Quaternary amine and DO NOT cross the BBB. Uses: Treatment of myasthenia gravis & to reverse curare-like overdose',
 cite(2, (NMJ, '39')))

add('nmj', 'reverse-curare-neostigmine',
 'A patient remains paralyzed after a curare-like drug. Which drug reverses the block by raising acetylcholine at the neuromuscular junction?',
 [('Neostigmine', R, 'A cholinesterase inhibitor used to reverse curare-like overdose; more acetylcholine competes the curare-like drug off the receptor.'),
  ('Succinylcholine', W, 'Succinylcholine is itself a paralyzing (depolarizing) drug; adding it deepens the paralysis.'),
  ('Atropine', W, 'Atropine blocks muscarinic receptors; it does not raise acetylcholine.'),
  ('Botulinum toxin', W, 'Botulinum toxin lowers acetylcholine release and relaxes muscle.')],
 'Curare-like drugs are competitive antagonists, so their block can be overcome by more acetylcholine. Neostigmine and pyridostigmine inhibit acetylcholinesterase, raise synaptic acetylcholine at the neuromuscular junction and reverse the block.',
 'Cholinesterase Inhibitors … Used to potentiate the actions of Ach … Reverse curare effects. PyriDOstigmine & Neostigmine … to reverse curare-like overdose',
 cite(2, (NMJ, '33, 39')), tags=['use'])

add('nmj', 'edrophonium',
 'Which statement about edrophonium is CORRECT?',
 [('It has a short duration of action', R, 'Edrophonium is short-acting and readily reversible; it is used to diagnose myasthenia gravis.'),
  ('It irreversibly inhibits acetylcholinesterase', W, 'Irreversible inhibition is the organophosphates.'),
  ('It is the drug of choice for Alzheimer’s disease', W, 'That is donepezil, rivastigmine and galantamine.'),
  ('It blocks M3 receptors in the eye', W, 'Blocking M3 in the eye is tropicamide.')],
 'Edrophonium is a cholinesterase inhibitor with a short duration of action that is readily reversible. It is used in the diagnosis of myasthenia gravis or when the medication dose needs adjusting (Tensilon test: transient increase in grip strength).',
 'Edrophonium (Enlon, Reversol): Short duration of action; Readily reversible; Use in the diagnosis of myasthenia gravis or if the medication need to be adjusted',
 cite(2, (NMJ, '38')))

add('nmj', 'adr-ache',
 'Donepezil is most likely to cause which of the following?',
 [('Diarrhea and salivation', R, 'Cholinesterase inhibitor adverse reactions are DUMBBELSS (diarrhea, urination, miosis, bradycardia, bronchial constriction, emesis, lacrimation, salivation, stimulation) from excess acetylcholine.'),
  ('Dry mouth and constipation', W, 'Those are anti-DUMBBELSS effects of muscarinic antagonists.'),
  ('Mydriasis', W, 'Mydriasis is an anti-DUMBBELSS effect; excess acetylcholine causes miosis.'),
  ('Tachycardia and bronchial dilation', W, 'Those are atropine effects; excess acetylcholine causes bradycardia and bronchial constriction.')],
 'Cholinesterase inhibitors raise synaptic acetylcholine, so their adverse reactions are the symptoms of excess acetylcholine: DUMBBELSS — diarrhea, urination, miosis, bradycardia, bronchial constriction, emesis, lacrimation, salivation, stimulation. Central effects include insomnia, agitation and dizziness.',
 'ADRs: Symptoms due to excess of Ach at synapses — DUMBBELSS; GI (>10%); CNS (>10%) Insomnia & agitation, Dizziness',
 cite(1, (NMJ, '41')))

add('nmj', 'moa-echothiophate',
 'Which of the following describes the mechanism of action of echothiophate?',
 [('Irreversible inhibitor of acetylcholinesterase', R, 'Echothiophate is an organophosphate inhibitor of acetylcholinesterase; organophosphates bind the enzyme covalently (irreversible).'),
  ('Reversible inhibitor of acetylcholinesterase in the brain', W, 'That is donepezil and rivastigmine; organophosphates bind the enzyme covalently.'),
  ('Non-selective muscarinic agonist', W, 'That is pilocarpine and carbachol, which act at the receptor directly.'),
  ('Muscarinic antagonist in the eye', W, 'That is tropicamide, which blocks M3 and dilates the pupil; echothiophate raises acetylcholine and constricts it.')],
 'Echothiophate is an organophosphate: it inhibits acetylcholinesterase and raises acetylcholine, which increases M3 activation in the ciliary muscle and lowers intraocular pressure by increasing aqueous humor outflow (glaucoma). Organophosphates form a stable covalent bond with the enzyme, so the inhibition is irreversible.',
 'Echothiophate (Phospholine) MOA: Organophosphate inhibitor of the acetylcholinesterase enzyme & ↑ Ach levels. Organophosphates: Forms a covalent bond with the enzyme that is very stable and slow (Irreversible)',
 cite(2, (NMJ, '42, 45')),
 note='The drug list does not say whether echothiophate is reversible; the slides call organophosphates irreversible, and on 10/5 he called echothiophate an irreversible acetylcholinesterase antagonist. Keyed so.')

add('nmj', 'soa-adr-echothiophate',
 'Echothiophate acts on M3 receptors in the ciliary muscle of the eye. It is most likely to cause which of the following?',
 [('Miosis and blurred vision', R, 'More acetylcholine on the M3 (Gq) receptors of the circular muscle of the pupil keeps it constricted (miosis), and the ciliary muscle locked for near vision blurs sight.'),
  ('Lacrimation', R, 'More acetylcholine on lacrimal gland M3: tearing, the L of DUMBBELSS.'),
  ('Stinging and redness of the eyes', R, 'Local irritation from drops placed in the eye (“anything that you put in the eye is gonna sting”).'),
  ('Mydriasis', W, 'Mydriasis is what tropicamide (an M3 antagonist) produces.'),
  ('Dry eyes', W, 'Raised acetylcholine increases lacrimation, not dryness.')],
 'Echothiophate raises acetylcholine and so increases M3 activation in the ciliary muscle (its site of action). Its listed adverse reactions are miosis and blurred vision, lacrimation, and stinging and redness of the eyes.',
 'ADR: Miosis and blurred vision; Lacrimation; Stinging and redness of the eyes',
 cite(2, (NMJ, '45')), multi=True)

add('nmj', 'botox',
 'Which of the following describes the mechanism of action of botulinum toxin?',
 [('Blocks acetylcholine release by cleaving SNARE', R, 'Botulinum toxin is an endopeptidase; it cleaves sites on SNARE proteins in the presynaptic terminal, so acetylcholine cannot be released.'),
  ('Competitively blocks muscle nicotinic (Nm) receptors', W, 'That is the curare-like drugs, which act on the postsynaptic receptor.'),
  ('Inhibits acetylcholinesterase in the synaptic cleft', W, 'That is the cholinesterase inhibitors, which raise acetylcholine.'),
  ('Depolarizes the motor end plate', W, 'That is succinylcholine at the Nm receptor; botulinum toxin acts before the receptor, on release.')],
 'Botulinum toxin acts at the presynaptic terminal. Its active fragments are endopeptidases whose substrates are the SNARE proteins needed for vesicle docking and exocytosis; cleaving them blocks acetylcholine release, which relaxes muscle.',
 'Botulinum toxin blocks ACh release by interfering with the machinery of transmitter release. The active fragments of botulinum toxins are endopeptidases; the SNARE proteins are their substrates. The botulinum toxin cleaves specific sites on SNARE proteins. By ↓ Ach release => Muscle relaxation',
 cite(2, (NMJ, '46, 50')),
 note='The drug list colours botulinum toxin red (antagonist); the slides describe it as blocking acetylcholine release, not as a receptor antagonist. Keyed to the slide wording.')

add('nmj', 'group-indirect-ache',
 'Which drugs act as indirect antagonists by inhibiting acetylcholinesterase?',
 [('Physostigmine', R, 'A “-stigmine”: blocks acetylcholinesterase, so acetylcholine rises (and it reaches the brain).'),
  ('Pyridostigmine', R, 'A “-stigmine”: blocks acetylcholinesterase at the neuromuscular junction, so acetylcholine rises.'),
  ('Neostigmine', R, 'A “-stigmine”: blocks acetylcholinesterase, so acetylcholine rises and can outcompete curare.'),
  ('Rivastigmine', R, 'A “-stigmine”: blocks acetylcholinesterase in the brain and periphery, so acetylcholine rises.'),
  ('Succinylcholine', W, 'A direct depolarizing agonist: it binds the Nm receptor itself, not the enzyme.'),
  ('Varenicline', W, 'A direct partial agonist: it binds the α4β2 Nn receptor itself, not the enzyme.'),
  ('Botulinum toxin', W, 'Prevents acetylcholine release; it does not inhibit acetylcholinesterase.')],
 'Indirect drugs at the neuromuscular junction bind the enzyme that breaks down acetylcholine, not the receptor: acetylcholinesterase antagonists such as physostigmine, pyridostigmine, neostigmine, donepezil, rivastigmine and echothiophate. A drug name ending in “stigmine” marks a cholinesterase inhibitor. Blocking the enzyme raises synaptic acetylcholine.',
 'Indirect Antagonist: Acetylcholinesterase enzyme antagonist — Blocks the breakdown of Ach, which ↑ Ach synaptic levels',
 cite('1–2', (NMJ, '10, 12')), multi=True)

add('nmj', 'group-agonist-nmj',
 'Which of the following drugs are direct nicotinic agonists?',
 [('Acetylcholine', R, 'The endogenous agonist: it opens the nicotinic channel (a depolarizing agent at Nm).'),
  ('Succinylcholine', R, 'A depolarizing agonist: it opens the Nm channel and holds it open.'),
  ('Varenicline', R, 'A partial agonist: it activates α4β2 neuronal nicotinic (Nn) receptors in the brain, submaximally.'),
  ('Rocuronium', W, 'It binds Nm but blocks it (competitive antagonist, non-depolarizing); it does not activate it.'),
  ('Neostigmine', W, 'An acetylcholinesterase inhibitor: it raises acetylcholine (indirect) but does not bind the receptor itself.'),
  ('Botulinum toxin', W, 'It prevents acetylcholine release, before the receptor; it lowers, not mimics, acetylcholine.')],
 'The nicotinic agonists are acetylcholine, nicotine, varenicline (selective partial agonist at α4β2 Nn) and succinylcholine. Curare-like drugs are direct antagonists; cholinesterase inhibitors are indirect.',
 'Nicotinic NN PCOL: Agonists — Ach; Nicotine; Varenicline (Chantix) => Selective partial agonist α4β2 NN receptors; Succinylcholine',
 cite(1, (NMJ, '7')), multi=True)

# ======================= CHOLINERGIC (chol) =======================
add('chol', 'moa-bethanechol',
 'Which of the following describes the mechanism of action of bethanechol?',
 [('Non-selective, reversible muscarinic (M1–M3) agonist', R, 'Bethanechol is grouped with acetylcholine, methacholine and carbachol as a non-selective muscarinic agonist.'),
  ('Non-selective, reversible muscarinic (M1–M3) antagonist', W, 'Blocking M1–M3 is atropine (a “trop” drug); bethanechol, a “chol” drug, activates them.'),
  ('Reversible inhibitor of acetylcholinesterase', W, 'That is physostigmine and neostigmine, which raise acetylcholine (indirect); bethanechol binds the receptor directly.'),
  ('Partial agonist at neuronal nicotinic (Nn) receptors', W, 'That is varenicline (brain α4β2 Nn); bethanechol acts only on muscarinic receptors.')],
 'Acetylcholine, methacholine, carbachol, bethanechol and pilocarpine are non-selective, reversible agonists at the muscarinic receptors (M1, M2, M3); being reversible and competitive, an overdose can be outcompeted by an antagonist. Apart from acetylcholine, they act only at muscarinic receptors, not nicotinic ones.',
 'Muscarinic Agonist MOA: Non-selective agonist for the muscarinic receptors (M1-3); Reversible',
 cite(2, (CHO, '11–12')))

add('chol', 'group-musc-agonists',
 'Which drugs are non-selective muscarinic agonists?',
 [('Methacholine', R, 'The “chol” marks a cholinergic agonist: it activates M1, M2 and M3.'),
  ('Carbachol', R, 'The “chol” marks a cholinergic agonist: it activates M1, M2 and M3.'),
  ('Pilocarpine', R, 'No “chol”, so it is known by name: a non-selective muscarinic agonist (M1–M3) with no effect on nicotinic receptors.'),
  ('Scopolamine', W, 'A non-selective muscarinic antagonist (it also blocks histamine and serotonin receptors): it blocks rather than activates.'),
  ('Tiotropium', W, 'A “trop” drug: an inhaled muscarinic antagonist that blocks rather than activates.'),
  ('Physostigmine', W, 'An acetylcholinesterase inhibitor; it raises acetylcholine but does not bind the receptor.')],
 'The direct muscarinic agonists are acetylcholine, methacholine, carbachol, bethanechol and pilocarpine; all are non-selective (M1, M2, M3) and reversible. The “chol” in methacholine, carbachol and bethanechol marks them as cholinergic; pilocarpine has no “chol” and has to be known by name. Physostigmine reaches the same receptors indirectly by raising acetylcholine.',
 'Muscarinic Agonist: Acetylcholine, Methacholine, Carbachol, Bethanechol, Pilocarpine & Cevimeline — Non-selective (M1, M2, & M3s), Reversible',
 cite('2–3', (CHO, '11')), multi=True)

add('chol', 'hydrolysis-agonists',
 'Which muscarinic agonists are NOT hydrolyzed by acetylcholinesterase?',
 [('Carbachol', R, 'Hydrolysis by acetylcholinesterase: carbachol − (none).'),
  ('Pilocarpine', R, 'Hydrolysis by acetylcholinesterase: pilocarpine − (none); it is a non-ester alkaloid.'),
  ('Acetylcholine', W, 'Acetylcholine is hydrolyzed the most (+++).'),
  ('Methacholine', W, 'Methacholine is hydrolyzed a little (+).')],
 'In the muscarinic agonist table, hydrolysis by acetylcholinesterase is +++ for acetylcholine, + for methacholine and absent (−) for carbachol and pilocarpine. Pilocarpine is an alkaloid, a non-ester, and is not hydrolyzed.',
 'Agonist / Hydrolysis by AchE: Ach +++; Methacholine +; Carbachol -; Pilocarpine -',
 cite(2, (CHO, '12')), multi=True)

add('chol', 'pilocarpine',
 'Which statement about pilocarpine is CORRECT?',
 [('It has no effect on nicotinic receptors', R, 'Pilocarpine binds only muscarinic receptors; it does not bind or activate nicotinic receptors.'),
  ('It binds muscarinic receptors irreversibly', W, 'The muscarinic agonists are all reversible and competitive; they bind and come off.'),
  ('It is selective for the M2 receptor', W, 'It is a non-selective muscarinic agonist (M1, M2, M3).'),
  ('It blocks muscarinic receptors and dries the mouth', W, 'It activates muscarinic receptors; it is used to treat dry mouth.')],
 'Pilocarpine is a non-selective, reversible muscarinic agonist (M1, M2, M3). It does not bind or activate nicotinic receptors; among the cholinergic agonists only acetylcholine acts at both nicotinic and muscarinic receptors. At the salivary glands (M3, Gq, ↑Ca++) it causes salivation.',
 'Pilocarpine (Alkaloids): Non-Ester and not hydrolyzed; No effect on Nicotinic receptors; Used topically to treat glaucoma and to treat dry mouth',
 cite(3, (CHO, '14')))

add('chol', 'adr-musc-agonist',
 'Which of the following would be the least likely effect of bethanechol?',
 [('Mydriasis', R, 'Muscarinic agonists cause miosis (M3 in the iris); mydriasis is an antagonist effect.'),
  ('Diarrhea', W, 'Likely: M3 in the gut increases peristalsis and secretion (the D of DUMBBELSS).'),
  ('Bradycardia', W, 'Likely: M2 (Gi) at the SA and AV node lowers heart rate.'),
  ('Bronchial constriction', W, 'Likely: M3 (Gq) contracts bronchial smooth muscle.'),
  ('Salivation', W, 'Likely: M3 on the salivary glands increases secretion.')],
 'Muscarinic agonists produce DUMBBELSS: diarrhea, urination, miosis, bradycardia, bronchial constriction, emesis, lacrimation, salivation, stimulation of the central nervous system. Bradycardia comes through M2 in the heart (Gi); the rest of the peripheral effects come through M3 (Gq, ↑Ca++).',
 'Autonomic Effects Evoked by Muscarinic Agonists: GI tract — Increase peristalsis & Secretion; Urinary Bladder — Micturation; Eye (Iris) — Miosis; Heart — Bradycardia; Lungs — Bronchial constriction; CNS — Vomiting; Glands — Secretion (Salivation & lacrimation)',
 cite(2, (CHO, '13')))

add('chol', 'moa-atropine',
 'Which of the following describes the mechanism of action of atropine?',
 [('Non-selective muscarinic (M1–M3) antagonist', R, 'Atropine is a naturally occurring alkaloid that blocks M1, M2 and M3, reversibly.'),
  ('Non-selective muscarinic (M1–M3) agonist', W, 'Activating M1–M3 is bethanechol, carbachol and the other “chol” agonists; atropine blocks the receptors (anti-DUMBBELSS).'),
  ('Selective M1 and M3 muscarinic antagonist', W, 'M1 and M3 is tiotropium’s profile on the slide; atropine blocks M2 as well, which is why it raises heart rate.'),
  ('Reversible inhibitor of acetylcholinesterase', W, 'That is physostigmine, which treats atropine poisoning.')],
 'Atropine is a non-selective, reversible muscarinic antagonist (M1, M2, M3), acting in the central nervous system and periphery. Blocking the receptors where acetylcholine produces DUMBBELSS gives the anti-DUMBBELSS picture.',
 'Muscarinic Antagonists: Naturally occurring Alkaloids; Non-selective and reversible; Atropine (M1, M2, and M3)',
 cite(3, (CHO, '17')))

add('chol', 'adr-atropine',
 'An overdose of atropine is most likely to cause which of the following?',
 [('Tachycardia', R, 'Blocking M2 (Gi) at the sinoatrial node removes the parasympathetic slowing, so heart rate rises.'),
  ('Mydriasis', R, 'Blocking M3 (Gq) on the circular muscle of the pupil removes the parasympathetic squeeze, so sympathetic α1 dilation is unopposed.'),
  ('Constipation', R, 'Blocking M3 (Gq) on gut smooth muscle removes the motility and tone that acetylcholine drives.'),
  ('Dry mouth', R, 'Blocking M3 (Gq) on the salivary glands stops the secretion that acetylcholine drives.'),
  ('Hallucinations and restlessness', R, 'Blocking central M1 at overdose gives the dose-dependent central effects on slide 32: hallucinations, restlessness and, further on, coma (“mad as a hatter”).'),
  ('Bronchial constriction', W, 'Atropine causes bronchial dilation; constriction is a muscarinic agonist effect.'),
  ('Miosis', W, 'Miosis is a muscarinic agonist effect; atropine dilates the pupil.')],
 'Atropine overdose gives anti-DUMBBELSS: M2 block in the heart raises heart rate; M3 block causes mydriasis, constipation, dry mouth and bronchial dilation; M1 block in the brain gives, as the dose rises, hallucinations, restlessness and coma (at ordinary anti-DUMBBELSS doses he describes sedation). Toxicity is summarized as dry as a bone, hot as a pistol, red as a beet, blind as a bat, mad as a hatter.',
 'Atropine OD of Muscarinic Antagonist — Anti-DUMBBELSS: M2 Heart = Gi = ↑ HR; M3 Pupil = Gq = Mydriasis; M3 GI = Gq = Constipation. Pharmacological effects: Dry mouth & constipation; Tachycardia; Bronchial dilation; Pupil dilation',
 cite(3, (CHO, '19, 32')), multi=True,
 note='Central nervous system convention in this bank: at anti-DUMBBELSS doses atropine sedates (10/5 “you’re gonna go sedated”); at overdose, slide 32 gives “hallucinations, restlessness, & coma — dose-dependent” and his belladonna story gives “mad as a hatter”. This stem says overdose, so it keys the slide-32 effects (changed 10/11 from “Sedation”, which fits the usual dose); L09-040 keys hallucinations and restlessness, L09-027 keys confusion. The drug list gives drowsiness for atropine and the slides give drowsiness for scopolamine.')

add('chol', 'atropine-heart',
 'Atropine raises heart rate by blocking which receptor?',
 [('M2 in the heart', R, 'M2 (Gi) at the SA and AV node lowers heart rate when acetylcholine binds; blocking it raises heart rate.'),
  ('M3 in the heart', W, 'M3 mediates smooth muscle, gland, eye and endothelial effects; the cardiac muscarinic receptor is M2.'),
  ('β1 in the heart', W, 'β1 is the adrenergic receptor that raises heart rate when activated; atropine does not act there.'),
  ('Neuronal nicotinic (Nn) in ganglia', W, 'Atropine is a muscarinic antagonist, not a nicotinic one.')],
 'Acetylcholine slows the heart through M2 (Gi, ↓cAMP) at the SA and AV node. Atropine blocks M2, so the parasympathetic brake is removed and heart rate rises; atropine is used for bradycardia or atrioventricular nodal block.',
 'Location? M2 Heart = Gi = ↑ HR. M2: AV & SA node',
 cite(3, (CHO, '10, 19')), tags=['apply'])

add('chol', 'atropine-organophosphate',
 'In organophosphate poisoning, how does atropine help?',
 [('It blocks excess acetylcholine at muscarinic sites', R, 'Atropine (M1, M2, M3 antagonist) reduces the effects of acetylcholine at muscarinic sites: anti-DUMBBELSS.'),
  ('It regenerates the phosphorylated acetylcholinesterase', W, 'Regenerating the enzyme is pralidoxime (2-PAM), the cholinesterase reactivator.'),
  ('It lowers acetylcholine release from the nerve terminal', W, 'That is botulinum toxin; atropine works after release, at the muscarinic receptor.'),
  ('It blocks nicotinic receptors at the neuromuscular junction', W, 'Atropine acts at muscarinic, not nicotinic, receptors.')],
 'Organophosphates irreversibly inhibit acetylcholinesterase, so acetylcholine builds up and produces severe DUMBBELSS. Atropine blocks M1, M2 and M3 and reduces the effects of acetylcholine at muscarinic sites; pralidoxime (2-PAM) reactivates the enzyme.',
 'Antidote for Overdose of Organophosphate AchE inhibitor: Atropine — M1, M2, & M3 Antag — Anti-DUMBBELSS. Atropine Uses: Treatment of Muscarinic Agonist overdose; Bradycardia or atrioventricular nodal block; Organophosphates Poisoning',
 cite(3, (NMJ, '44'), (CHO, '20')), tags=['use'])

add('chol', 'moa-scopolamine',
 'Which of the following describes the mechanism of action of scopolamine?',
 [('Muscarinic, histamine and serotonin antagonist', R, 'Scopolamine is a non-selective, reversible alkaloid antagonist at muscarinic, histamine and serotonin receptors.'),
  ('Selective antagonist at M3 receptors in the bladder', W, 'That is solifenacin and trospium; scopolamine is very non-selective and acts mainly in the brain.'),
  ('Non-selective muscarinic (M1–M3) agonist', W, 'That is pilocarpine and the other agonists; scopolamine blocks the receptors, it does not activate them.'),
  ('Inhibitor of acetylcholinesterase in the brain', W, 'That is donepezil and the other lipophilic cholinesterase inhibitors; scopolamine blocks the receptor, not the enzyme.')],
 'Scopolamine, like atropine, is a naturally occurring, non-selective and reversible muscarinic antagonist; it also antagonizes histamine and serotonin receptors. It penetrates the central nervous system more rapidly than atropine and is used for motion sickness.',
 'Scopolamine — Antagonist to the Muscarinic, Histamine and serotonin receptors',
 cite(3, (CHO, '17')),
 note='The drug list calls scopolamine a non-selective muscarinic antagonist (M1, M2, M3) and does not mention histamine or serotonin receptors; the slide does, and on 10/5 he said the same (“not only blocks all the muscarinics, but also histamine and serotonin receptors”). Keyed to the slide and transcript.')

add('chol', 'scopolamine-cns',
 'Which statement about scopolamine is CORRECT?',
  [('It causes drowsiness', R, 'Scopolamine crosses into the brain faster than atropine and blocks central M1 (and, being very non-selective, H1 as well); with those receptors blocked the patient is drowsy, with euphoria and amnesia, and the peripheral anti-DUMBBELSS effects come with it.'),
  ('It does not cross into the CNS', W, 'Not crossing the blood–brain barrier describes neostigmine and pyridostigmine.'),
  ('It causes salivation and diarrhea', W, 'Those are muscarinic agonist (DUMBBELSS) effects; scopolamine causes dry mouth and constipation.'),
  ('It blocks only the M2 receptor', W, 'Scopolamine is very non-selective: all muscarinic receptors plus histamine and serotonin receptors.')],
 'Scopolamine is a muscarinic antagonist whose site of action is mainly the central nervous system (CNS), which it penetrates more rapidly. It causes drowsiness, euphoria and amnesia; it blocks emesis, but the other anti-DUMBBELSS effects (dry mouth, constipation, urinary retention) come with it.',
 'Scopolamine: Penetrates the CNS more rapidly; Motion sickness; Drowsiness, euphoria, amnesia; Anti-DUMBBELSS',
 cite(3, (CHO, '24')))

add('chol', 'benztropine',
 'Benztropine is a muscarinic antagonist. Where is its site of action?',
 [('The central nervous system', R, 'Benztropine, an atropine analog, blocks M1 in the brain; it is used in Parkinson’s patients for tremor and rigidity.'),
  ('The lungs, by inhalation', W, 'That is ipratropium, tiotropium, aclidinium and umeclidinium.'),
  ('M3 receptors in the bladder', W, 'Bladder M3 is the site of oxybutynin, trospium and solifenacin; benztropine favors M1 in the brain.'),
  ('The eye (pupil)', W, 'The eye is tropicamide’s site (M3 block, mydriasis); benztropine acts in the brain.')],
 'In Parkinson’s disease, 70–80% of the dopaminergic neurons from the substantia nigra to the striatum are lost and acetylcholine activity is left unopposed. Benztropine, an analog of atropine, is more selective for M1 receptors in the brain, so it has fewer anti-DUMBBELSS effects elsewhere; it is an add-on to L-dopa for tremor and rigidity.',
 'Benztropine (Cogentin): Parkinson’s Pts treated with L-Dopa; Tremor & rigidity; Basal Ganglia; Dopaminergic Neuron 70-80% loss',
 cite(3, (CHO, '25')),
 note='The drug list calls benztropine a non-selective muscarinic antagonist (M1, M2, M3); the slide names the drug and its use without its selectivity. On 10/5 he said benztropine is more selective for M1 in the brain than atropine, with fewer anti-DUMBBELSS effects elsewhere. Only the site of action (central nervous system) is keyed.')

add('chol', 'tropicamide',
 'Tropicamide dilates the pupil by:',
 [('Blocking M3, leaving the SNS unopposed', R, 'The parasympathetic system constricts the pupil through M3 (Gq → IP3, Ca++); blocking M3 leaves the sympathetic nervous system (SNS) unopposed → mydriasis.'),
  ('Activating α1 receptors on the radial muscle', W, 'Activating α1 to cause mydriasis is phenylephrine; tropicamide is a “trop” muscarinic antagonist.'),
  ('Inhibiting acetylcholinesterase in the eye', W, 'Inhibiting acetylcholinesterase in the eye (echothiophate) raises acetylcholine on M3 and causes miosis, the opposite.'),
  ('Activating M3 receptors in the ciliary muscle', W, 'M3 activation (Gq, Ca++) constricts the pupil (miosis); tropicamide binds M3 with no efficacy.')],
 'The sympathetic nervous system (SNS) dilates the pupil and the parasympathetic nervous system (PNS) constricts it through M3 (Gq → PLC → IP3 and Ca++). Tropicamide blocks M3 in the eye, so the SNS is unopposed and the pupil dilates (mydriasis).',
 'Tropicamide — Use: Optical (Pupil Dilation). Rational? SNS dilate the pupils; PNS constrict the pupils — M3 => Gq => PLC => IP3 & Ca++ = Pupil Constriction (miosis). SNS is unopposed => Mydriasis',
 cite(3, (CHO, '26')), tags=['apply'])

add('chol', 'ipra-vs-tio',
 'Which statement correctly tells ipratropium and tiotropium apart?',
 [('Ipratropium is short acting; tiotropium is long acting', R, 'Ipratropium is the short-acting muscarinic antagonist (SAMA, 3–4 times a day); tiotropium is a long-acting muscarinic antagonist (LAMA, once a day).'),
  ('Ipratropium is long acting; tiotropium is short acting', W, 'Reverses the two: ipratropium is the SAMA, tiotropium the LAMA.'),
  ('Both are agonists at M3 in bronchial smooth muscle', W, 'Both are antagonists; M3 activation constricts the bronchi.'),
  ('Both reach high levels in the blood after inhaling', W, 'Both were built for very low bioavailability, so they stay mainly in the lungs.')],
 'Both are inhaled muscarinic antagonists used in the lungs, where M3 (Gq → IP3, Ca++) constricts bronchial smooth muscle and only the parasympathetic system innervates. Ipratropium is a short-acting muscarinic antagonist (SAMA); tiotropium is a long-acting muscarinic antagonist (LAMA). Both have very low bioavailability and stay mainly in the airways.',
 'Ipratropium (Atrovent): M1, M2, and M3; SAMA: Short acting (3-4x/Day). Tiotropium (Spiriva): M1 and M3; LAMA: Long acting (1x/Day)',
 cite(3, (CHO, '28')), tags=['tell'],
 note='The slide gives ipratropium as M1, M2 and M3 and tiotropium as M1 and M3. On 10/5 he called both “less selective” and said either could affect M2 or M3 if it got into the circulation. The receptor profiles are therefore not keyed; short versus long acting is.')

add('chol', 'tiotropium-heart-rate',
 'Inhaled tiotropium is unlikely to change heart rate. Which of the following is the reason?',
 [('It stays mainly in the lungs', R, 'Its chemical structure gives very low bioavailability: inhaled drug stays in the airways and what is swallowed does not reach the blood, so the M2 (Gi) receptors of the sinoatrial node are rarely reached and heart rate does not change.'),
  ('It blocks nicotinic, not muscarinic, receptors', W, 'Tiotropium is a “trop” drug, a muscarinic antagonist (M1 and M3 on the slide, less selective in his words); it has no affinity for nicotinic receptors, and a nicotinic block would not spare the heart anyway.'),
  ('It is an agonist at M2 in the heart', W, 'Tiotropium binds muscarinic receptors with affinity and no efficacy; an M2 agonist would slow the heart, not spare it.'),
  ('It activates β1 receptors in the heart', W, 'β1 (Gs) is the adrenergic receptor that speeds the heart; tiotropium has no affinity for it, and activating it would change heart rate rather than leave it alone.')],
 'M2 receptors at the SA and AV node slow the heart, so blocking them would raise heart rate. Tiotropium and ipratropium are less selective inhaled muscarinic antagonists, but their chemical structure gives very low bioavailability, so they stay mainly in the lungs and seldom reach the heart.',
 'Tiotropium (Spiriva): M1 and M3; LAMA: Long acting (1x/Day)',
 cite(3, (CHO, '10, 28')),
 note='The drug list says heart rate is not affected because tiotropium does not target M2, and the slide gives tiotropium as M1 and M3. On 10/5 he said tiotropium is less selective and could affect M2 if it went systemic, and that its low bioavailability keeps it in the lungs (“they don’t get systemic”). Keyed to what he said. The distractor “It does not bind M2 receptors” was removed on 10/11: with slide 28 (M1 and M3) and the list (“does not target M2”) it was a defensible answer, so it was replaced by a nicotinic option that is wrong on any source.')

add('chol', 'aclidinium',
 'Which statement about aclidinium and umeclidinium is CORRECT?',
 [('They have high affinity for M3 and dissociate slowly', R, 'They bind M3 tightly (high affinity); binding is reversible, but dissociation is slow, so they are very long acting. Site of action: the lungs.'),
  ('They are irreversible M3 antagonists', W, 'They are reversible, with slow dissociation.'),
  ('They are muscarinic agonists for dry mouth', W, 'The muscarinic agonist used for dry mouth is pilocarpine.'),
  ('They act on M3 in the bladder for overactive bladder', W, 'That is oxybutynin and the other overactive-bladder drugs; aclidinium and umeclidinium are inhaled and act in the lungs.')],
 'Aclidinium and umeclidinium are inhaled muscarinic antagonists acting in the lungs. They bind M3 with high affinity and are more selective for M3 than ipratropium and tiotropium; the binding is reversible, but they dissociate slowly, so they are very long acting (long-acting muscarinic antagonists).',
 'Aclidinium and Umeclidinium: High affinity for the M3 (reversible, but slow dissociation)',
 cite(4, (CHO, '28')))

add('chol', 'soa-lungs',
 'Which muscarinic antagonists have the lungs as their site of action?',
 [('Ipratropium', R, 'Inhaled and built for very low bioavailability, so it stays in the lungs (short-acting muscarinic antagonist).'),
  ('Tiotropium', R, 'Inhaled and built for very low bioavailability, so it stays in the lungs (long-acting muscarinic antagonist).'),
  ('Umeclidinium', R, 'Inhaled; it binds lung M3 tightly (high affinity, slow dissociation), so it is very long acting.'),
  ('Oxybutynin', W, 'Its site of action is M3 in the bladder (overactive bladder), not the lungs.'),
  ('Tropicamide', W, 'Its site of action is the eye: M3 block dilates the pupil.'),
  ('Benztropine', W, 'Its site of action is the brain (M1), as an add-on in Parkinson’s disease.')],
 'The inhaled muscarinic antagonists (less systemic effect) are ipratropium, tiotropium, aclidinium and umeclidinium. In the lungs only the parasympathetic system innervates bronchial smooth muscle, where M3 causes bronchial constriction.',
 'Muscarinic Antagonists: Inhaled (less systemic effect) — Ipratropium; Tiotropium; Aclidinium and Umeclidinium',
 cite('3–4', (CHO, '27–28')), multi=True)

add('chol', 'moa-oab',
 'Which of the following describes the mechanism of action of oxybutynin?',
 [('Muscarinic antagonist favoring M3', R, 'Oxybutynin and the other overactive-bladder drugs are non-selective, reversible muscarinic antagonists that are more selective toward bladder M3.'),
  ('β3 agonist in bladder smooth muscle', W, 'That is mirabegron, which relaxes the bladder through β3 (Gs); oxybutynin works by blocking M3.'),
  ('Non-selective muscarinic agonist', W, 'That is bethanechol, which contracts the bladder through M3; oxybutynin blocks that receptor.'),
  ('α1 antagonist in the urethra', W, 'That is prazosin, terazosin, doxazosin and tamsulosin (adrenergic); oxybutynin acts on muscarinic M3.')],
 'Oxybutynin, trospium and solifenacin are reversible muscarinic antagonists designed to be more selective toward the M3 receptors in the bladder. Blocking bladder M3 relaxes the bladder and decreases urgency, frequency and leakage in overactive bladder.',
 'Muscarinic Antagonists for Overactive Bladder Disorders … MOA: Non-selective, reversible, and hepatic metabolism (3A4 or 2D6); More selective towards the M3 receptors in the bladder',
 cite(4, (CHO, '29')))

add('chol', 'oab-cns',
 'Which statement about oxybutynin and solifenacin is CORRECT?',
 [('Oxybutynin is more likely to cause sedation', R, 'Oxybutynin is less selective: it blocks M1 in the brain as well as M3, so it causes sedation; solifenacin is more selective for M3.'),
  ('Solifenacin is more likely to cause sedation', W, 'Reversed: solifenacin is the more M3-selective drug, with fewer central effects.'),
  ('Only oxybutynin can cause anti-DUMBBELSS', W, 'All of them can; a high enough dose of solifenacin gives all the anti-DUMBBELSS effects.'),
  ('Both act mainly on M2 in the bladder', W, 'The bladder target is M3; M2 is the cardiac muscarinic receptor.')],
 'All overactive-bladder antagonists can cause anti-DUMBBELSS, especially dry mouth and constipation (M3). Central effects (drowsiness, dizziness, confusion) follow M1 block: oxybutynin (M1 and M3, the oldest and cheapest) most, and least the M3-selective solifenacin and trospium. At therapeutic doses the M3-selective drugs act more on the bladder and cause fewer anti-DUMBBELSS effects; at higher doses they cause them all.',
 'Order of drugs with CNS effects (Drowsiness, dizziness, & confusion): M1 & M3 — Oxybutynin; M1 & M3 — Tolterodine, Fesoterodine; M3 — Solifenacin, Darifenacin, Trospium',
 cite(4, (CHO, '30')), tags=['tell'],
 note='The drug list says solifenacin, darifenacin and trospium are “least likely to cause anti-DUMBBELSS”; the slide says all of them can cause anti-DUMBBELSS and places the three lowest for central effects. On 10/5 he said both: the M3-selective drugs cause fewer anti-DUMBBELSS effects at therapeutic doses, but “if I give enough of VESIcare, I’m gonna get all the anti-dumbbells”. He named oxybutynin, trospium and solifenacin as the three overactive-bladder drugs for the exam.')

add('chol', 'adr-oab',
 'Which adverse effects are shared by all the overactive-bladder muscarinic antagonists?',
 [('Xerostomia (dry mouth)', R, 'All muscarinic antagonists: M3 block on salivary glands.'),
  ('Constipation', R, 'All muscarinic antagonists: M3 block in the gut.'),
  ('Diarrhea', W, 'Diarrhea is a muscarinic agonist (DUMBBELSS) effect.'),
  ('Miosis', W, 'Miosis is an agonist effect; antagonists dilate the pupil.'),
  ('Bradycardia', W, 'Bradycardia is an agonist effect (M2); antagonists raise heart rate.')],
 'All overactive-bladder antagonists (oxybutynin, trospium, solifenacin and the others) have the potential to cause anti-DUMBBELSS; the more M3-selective ones need a higher dose to do so. The effects shared by all muscarinic antagonists through M3 are xerostomia (dry mouth) and constipation.',
 'All have the potential to cause anti-DUMBBELSS: Xerostomia (dry mouth) and constipation — M3 — All Musc. Antag',
 cite(4, (CHO, '30')), multi=True)

add('chol', 'moa-nitrates',
 'Which of the following describes the mechanism of action of nitroglycerin?',
 [('Donates nitric oxide, which raises cGMP', R, 'As nitroglycerin is metabolized it gives off nitric oxide, which activates soluble guanylyl cyclase (sGC) in the smooth muscle; more cyclic guanosine monophosphate (cGMP) is made and the vessel relaxes.'),
  ('Blocks phosphodiesterase, which raises cGMP', W, 'That is sildenafil, tadalafil and vardenafil, which slow cGMP breakdown; nitroglycerin adds nitric oxide, which makes more cGMP.'),
  ('Activates M3 receptors on the endothelium', W, 'That is a muscarinic agonist; nitroglycerin donates nitric oxide itself.'),
  ('Blocks α1 receptors on blood vessels', W, 'That is prazosin and the other α1 antagonists, which dilate without nitric oxide or cGMP.')],
 'Nitroglycerin, nitroprusside and isosorbide dinitrate/mononitrate are nitric oxide donors. Nitric oxide activates soluble guanylyl cyclase (sGC), which raises cyclic guanosine monophosphate (cGMP), a potent vasodilator; the result is vasodilation and lower blood pressure.',
 'Nitroglycerine, Nitroprusside, Isosorbide di / mononitrate (donor): Donate nitric oxide; NO → sGC → ↑cGMP; Vasodilation; Lower blood pressure; cGMP is a potent vasodilator',
 cite(4))

add('chol', 'moa-pde',
 'Which of the following describes the mechanism of action of sildenafil?',
 [('Blocks phosphodiesterase, so cGMP rises', R, 'Sildenafil blocks phosphodiesterase (PDE), the enzyme that breaks cyclic guanosine monophosphate (cGMP) down; the cGMP that nitric oxide made lasts longer and the smooth muscle stays relaxed.'),
  ('Donates nitric oxide, so cGMP rises', W, 'That is nitroglycerin, nitroprusside and isosorbide, which make more cGMP; sildenafil slows its breakdown.'),
  ('Blocks muscarinic M3 receptors on vessels', W, 'That is a muscarinic antagonist; vascular M3 is quiet at rest, and sildenafil acts on the enzyme that breaks down cGMP.'),
  ('Activates β2 receptors on vascular smooth muscle', W, 'That is the β2 agonists (albuterol and others), which raise cAMP, not cGMP; sildenafil acts on phosphodiesterase.')],
 'Sildenafil, tadalafil and vardenafil block phosphodiesterase (PDE), the enzyme that breaks down cyclic guanosine monophosphate (cGMP). More cGMP gives vasodilation and lower blood pressure; they are used for erectile dysfunction. The list colours them as indirect antagonists.',
 'Sildenafil, Tadalafil, Vardenafil (indirect antagonist): Blocks PDE → increase cGMP; Vasodilation; Lower blood pressure; Blocks enzyme that breaks down cGMP = more cGMP',
 cite(4))

add('chol', 'group-cgmp',
 'Which drugs lower blood pressure by raising cGMP in blood vessels?',
 [('Nitroprusside', R, 'Nitric oxide donor → soluble guanylyl cyclase → ↑ cyclic guanosine monophosphate (cGMP).'),
  ('Isosorbide mononitrate', R, 'A nitric oxide donor: nitric oxide activates soluble guanylyl cyclase, so cGMP rises.'),
  ('Tadalafil', R, 'Blocks phosphodiesterase, the enzyme that breaks down cGMP, so cGMP rises.'),
  ('Prazosin', W, 'Prazosin lowers blood pressure by blocking α1 receptors, not through cGMP.'),
  ('Albuterol', W, 'A β2 agonist: it raises cyclic AMP (cAMP), not cGMP.'),
  ('Atropine', W, 'A muscarinic antagonist; it neither makes nitric oxide nor blocks phosphodiesterase, so cGMP does not rise.')],
 'Two groups on the list end in more cyclic guanosine monophosphate (cGMP): nitric oxide donors (nitroglycerin, nitroprusside, isosorbide), which make more of it, and phosphodiesterase blockers (sildenafil, tadalafil, vardenafil), which stop its breakdown. Both give vasodilation and lower blood pressure.',
 'Donate nitric oxide; NO → sGC → ↑cGMP … Blocks PDE → increase cGMP … Vasodilation; Lower blood pressure',
 cite(4), multi=True)

# ======================= ADRENERGIC (adr) =======================
add('adr', 'moa-phenylephrine',
 'Which of the following describes the mechanism of action of phenylephrine?',
 [('α1 agonist', R, 'Phenylephrine activates α1 (Gq, ↑Ca++) in blood vessels and the eye: vasoconstriction and mydriasis.'),
  ('α2 agonist', W, 'That is clonidine and the other α2 agonists, which suppress sympathetic outflow (Gi); phenylephrine activates α1 (Gq).'),
  ('Selective α1 antagonist', W, 'That is prazosin and the other -osins, which block the receptor phenylephrine activates.'),
  ('β1 agonist', W, 'That is dobutamine, acting on the heart; phenylephrine constricts vessels through α1.')],
 'Phenylephrine activates α1 receptors (Gq, ↑Ca++) on blood vessels (vasoconstriction; nasal decongestant; higher preload and afterload) and in the eye (mydriasis). Its adverse reactions are burning, blurred vision, rebound congestion and higher blood pressure (care in patients with hypertension).',
 'Phenylephrine (agonist): α1 agonist; SOA: Blood vessels, Eyes',
 cite(4))

add('adr', 'adr-phenylephrine',
 'Phenylephrine used as a nasal decongestant is most likely to cause which of the following?',
 [('Rebound congestion', R, 'A known adverse reaction of the α1 decongestant; he warned not to use it for more than 3 days.'),
  ('Orthostatic hypotension followed by reflex tachycardia', W, 'That is the α1 antagonists (prazosin and others), which dilate vessels; phenylephrine constricts them.'),
  ('Dry mouth', W, 'Dry mouth is the common complaint with clonidine (α2 agonist).'),
  ('Hypertensive crisis on abrupt withdrawal', W, 'A hypertensive crisis on withdrawal follows an α2 agonist (clonidine) whose receptors have up-regulated; a nasal α1 agonist used too long gives rebound congestion, not a pressure crisis.')],
 'Phenylephrine’s adverse reactions are burning, blurred vision, rebound congestion (do not use for more than 3 days) and higher blood pressure, so care is needed in patients with hypertension. The list attributes the rebound congestion to receptor down-regulation; that cause was not given in lecture.',
 'HTN, Burning & nasal discharge, rebound congestion … Down-reg → rebound congestion; Avoid in patients with HTN',
 cite(4))

add('adr', 'moa-cocaine',
 'Which of the following describes the mechanism of action of cocaine?',
 [('Norepinephrine reuptake inhibitor', R, 'Cocaine blocks the norepinephrine transporter (NET), so norepinephrine stays in the synapse and activates postsynaptic receptors: an indirect-acting drug.'),
  ('Stimulates presynaptic release of norepinephrine and dopamine', W, 'That is amphetamine and methylphenidate, which push norepinephrine out; cocaine blocks its reuptake.'),
  ('Irreversible inhibitor of MAO-A and MAO-B', W, 'That is phenelzine, which blocks the breakdown of norepinephrine by monoamine oxidase; cocaine blocks reuptake.'),
  ('α1 agonist', W, 'That is phenylephrine, a direct agonist; cocaine acts indirectly, on reuptake.')],
 'Cocaine is a reuptake inhibitor: it blocks the norepinephrine transporter (NET), so more norepinephrine stays in the synapse and activates the postsynaptic receptors. Effects: severe vasoconstriction in blood vessels (α1; nosebleeds and septum damage when snorted), excitation in the central nervous system, and a faster heart that can lead to a heart attack.',
 'Cocaine (indirect antagonist): NE reuptake inhibitor; CNS; HTN, tachycardia, arrythmias, restlessness',
 cite(5))

add('adr', 'moa-amphetamine',
 'Which of the following describes the primary mechanism of action of methylphenidate?',
 [('Stimulates release of norepinephrine and dopamine', R, 'Like the amphetamines, methylphenidate pushes norepinephrine and dopamine (and, he added, serotonin) out of the presynaptic terminal; it does not bind the receptors.'),
  ('Norepinephrine reuptake inhibitor', W, 'That is cocaine, a complete NET blocker; the amphetamine-like drugs inhibit reuptake only weakly, as a secondary action.'),
  ('Selective, irreversible monoamine oxidase B inhibitor', W, 'That is selegiline, which blocks the breakdown of norepinephrine; methylphenidate pushes it out of the terminal.'),
  ('Central α2 agonist', W, 'That is clonidine and guanfacine, which suppress norepinephrine release, the opposite of methylphenidate.')],
 'Dextroamphetamine/amphetamine, methylphenidate, lisdexamphetamine and dexmethylphenidate work mainly by stimulating presynaptic release of norepinephrine, dopamine and serotonin, with weak-to-moderate inhibition of reuptake and of monoamine oxidase. More sympathetic outflow gives higher blood pressure and heart rate, tremor, sweating and loss of appetite.',
 'Stimulate pre-synaptic release of NE & DA (indirect antagonist); CNS; HTN, tachycardia, arrythmias, restlessness, loss of appetite',
 cite(5))

add('adr', 'phenelzine',
 'Which statement about phenelzine is CORRECT?',
 [('It can cause a hypertensive crisis with dietary tyramine', R, 'With MAO-A and MAO-B blocked irreversibly, tyramine from fermented foods is not broken down: a hypertensive crisis (the “cheese effect”).'),
  ('It is a selective, reversible monoamine oxidase B inhibitor', W, 'Phenelzine is non-selective (MAO-A and MAO-B) and irreversible; selegiline is the selective MAO-B drug.'),
  ('It blocks norepinephrine reuptake', W, 'Blocking reuptake through the NET is cocaine; phenelzine blocks the enzyme that breaks norepinephrine down.'),
  ('It is a direct α1 agonist', W, 'That is phenylephrine; phenelzine acts indirectly, on monoamine oxidase.')],
 'Phenelzine irreversibly inhibits both monoamine oxidase A and B (MAO-A and MAO-B), so the breakdown of norepinephrine is inhibited. Its serious adverse reaction is a hypertensive crisis from dietary tyramine in fermented foods (cheese, bread, wine): the “cheese effect”.',
 'Phenelzine: Non-selective MOA-A & MOA-B irreversible antagonist; Inhibits breakdown of NE; Serious ADR → HTN crisis due to dietary Tyramine',
 cite(5))

add('adr', 'mao-tell',
 'Which drug is a selective, irreversible inhibitor of monoamine oxidase B (MAO-B)?',
 [('Selegiline', R, 'Selegiline: selective MAO-B irreversible antagonist (low doses).'),
  ('Phenelzine', W, 'Phenelzine inhibits both MAO-A and MAO-B (non-selective).'),
  ('Cocaine', W, 'Cocaine is a norepinephrine reuptake inhibitor, not a monoamine oxidase inhibitor.'),
  ('Mirtazapine', W, 'Mirtazapine is an α2 (and α1, muscarinic, H1) antagonist.')],
 'Both monoamine oxidase (MAO) drug groups inhibit breakdown of norepinephrine and are irreversible. Phenelzine blocks MAO-A and MAO-B (non-selective); selegiline blocks MAO-B (B for brain) selectively, so it carries no tyramine “cheese effect”.',
 'Selegiline, Rasagiline: SELECTIVE MAO-B irreversible antagonist; Inhibits breakdown of NE',
 cite(5), tags=['tell'])

add('adr', 'group-indirect-reuptake-release',
 'Which drugs raise synaptic norepinephrine indirectly rather than binding adrenergic receptors?',
 [('Cocaine', R, 'It blocks the norepinephrine transporter (NET), so released norepinephrine stays in the synapse.'),
  ('Methylphenidate', R, 'Stimulates presynaptic release of norepinephrine and dopamine.'),
  ('Phenelzine', R, 'Inhibits monoamine oxidase, the enzyme that breaks down norepinephrine.'),
  ('Selegiline', R, 'It inhibits monoamine oxidase B (MAO-B), so less norepinephrine is broken down.'),
  ('Phenylephrine', W, 'It binds α1 itself (a direct agonist); it does not change norepinephrine levels.'),
  ('Clonidine', W, 'It binds α2 itself (a direct agonist) and lowers norepinephrine release.'),
  ('Prazosin', W, 'It binds α1 itself and blocks it (a direct antagonist).')],
 'The indirect adrenergic drugs act on norepinephrine handling, not on the receptor: cocaine blocks reuptake through the norepinephrine transporter; amphetamines and methylphenidate stimulate release; phenelzine and selegiline inhibit breakdown by monoamine oxidase (MAO). Each one leaves more norepinephrine at the receptors, so the effects are sympathetic: higher blood pressure and heart rate. The direct drugs (phenylephrine, clonidine, prazosin) bind the receptor themselves.',
 'Cocaine: NE reuptake inhibitor. Amphetamine/Methylphenidate: Stimulate pre-synaptic release of NE & DA. Phenelzine, Selegiline, Rasagiline: Inhibits breakdown of NE',
 cite(5), multi=True)

add('adr', 'moa-prazosin',
 'Which of the following describes the mechanism of action of doxazosin?',
 [('Selective, reversible α1 antagonist', R, 'Prazosin, terazosin, doxazosin and tamsulosin (α1a) are selective, reversible α1 antagonists.'),
  ('Non-selective, irreversible α1 and α2 antagonist', W, 'That is phenoxybenzamine (covalent bond); the -osins are selective and reversible.'),
  ('α2 agonist', W, 'That is clonidine and the related α2 agonists, which lower sympathetic outflow from the brain; doxazosin blocks α1 in the periphery.'),
  ('β1, β2 and α1 antagonist', W, 'That is carvedilol and labetalol; doxazosin blocks α1 only.')],
 'Prazosin, terazosin, doxazosin and tamsulosin block α1 receptors selectively and reversibly (tamsulosin is listed for α1a). Sites listed: brain, eye, nose, blood vessels and urethra. Blocking α1 on blood vessels decreases preload and afterload.',
 'Prazosin, Terazosin, Doxazosin, Tamsulosin → α1a: SELECTIVE α1 antagonist reversible',
 cite(5))

add('adr', 'adr-alpha1-block',
 'Prazosin is most likely to cause which of the following?',
 [('Orthostatic hypotension leading to reflex tachycardia', R, 'Blocking α1 dilates veins (blood pools on standing) and arteries; the baroreceptors then speed the heart.'),
  ('Rebound congestion', W, 'That follows overuse of phenylephrine, an α1 agonist; an α1 antagonist worsens nasal congestion directly.'),
  ('Hypertensive crisis when the drug is stopped abruptly', W, 'That is the α2 agonists (clonidine and others, receptor up-regulation); prazosin’s problem is the first dose.'),
  ('Dry mouth', W, 'Dry mouth is the common complaint with clonidine (α2 agonist).')],
 'Blocking α1 relaxes veins (blood pools, orthostatic hypotension and syncope, the first-dose effect) and arteries (the baroreceptors respond with reflex tachycardia). Blurred vision (α1 in the eye) and headache (common to vasodilators) complete the slide’s list; the drug list adds sexual dysfunction.',
 'Headache; Blurred vision; Orthostatic hypotension → reflex tachycardia; Sexual dysfunction',
 cite(5))

add('adr', 'phenoxybenzamine',
 'Which statement about phenoxybenzamine is CORRECT?',
 [('It blocks α1 and α2 irreversibly', R, 'It forms covalent bonds with α1 and α2, so released norepinephrine cannot outcompete it and the effect lasts longer.'),
  ('It blocks α1 selectively and reversibly', W, 'That is prazosin, terazosin, doxazosin and tamsulosin; phenoxybenzamine is non-selective and covalently bound.'),
  ('It activates α2 receptors in the brain', W, 'Activating central α2 is clonidine and the related agonists.'),
  ('It blocks β1 and β2 receptors', W, 'That is propranolol, pindolol and timolol; phenoxybenzamine blocks α receptors.')],
 'Phenoxybenzamine blocks α1 and α2 non-selectively and irreversibly, which decreases peripheral resistance and gives a longer duration of action. The list notes its α2 block on parasympathetic fibers causes gastrointestinal stimulation, and that it can control a phenelzine hypertensive crisis short term.',
 'Phenoxybenzamine: Non-selective α1 & α2 antagonist irreversible; Decrease peripheral resistance; Longer duration of action (irreversible → highest affinity for α1)',
 cite('5–6'))

add('adr', 'phenoxybenzamine-gi',
 'Phenoxybenzamine is most likely to cause gastrointestinal (GI) stimulation by:',
 [('Blocking α2 on the parasympathetic fibers', R, 'Norepinephrine on α2 (Gi) on the parasympathetic nerve normally cuts acetylcholine release; with that brake blocked, more acetylcholine reaches gut M3.'),
  ('Activating α1 receptors on gut smooth muscle', W, 'Phenoxybenzamine binds α1 and α2 covalently with no efficacy; it activates nothing.'),
  ('Inhibiting acetylcholinesterase in the gut', W, 'That is the cholinesterase inhibitors (the -stigmines); phenoxybenzamine acts on adrenergic receptors, not the enzyme.'),
  ('Blocking M3 receptors in the gut', W, 'Blocking gut M3 (Gq) removes the squeeze and gives constipation, not stimulation.')],
 'In the gut, sympathetic norepinephrine acts on α2 (Gi, inhibitory) on the parasympathetic (PNS) nerve terminal and cuts acetylcholine release. Phenoxybenzamine blocks α2 irreversibly and removes that brake, so more acetylcholine reaches gut M3: cramping and diarrhea. An α2 agonist such as clonidine does the opposite: less acetylcholine and constipation.',
 'GI stimulation (α2 on PNS fiber blocked). [α2 agonists:] constipation (activates GI inhibitory negative feedback pathway → less Ach)',
 cite(6), tags=['apply'])

add('adr', 'mirtazapine',
 'Which receptor does mirtazapine block to cause drowsiness?',
 [('H1', R, 'Blocking H1 (with muscarinic receptors) in the brain causes sedation and drowsiness.'),
  ('α1', W, 'Mirtazapine blocks α1 too, but that relaxes peripheral vessels (edema); the sedation is from H1 block.'),
  ('α2', W, 'α2 block enhances release of norepinephrine and serotonin, the antidepressant effect, not sedation.'),
  ('β1', W, 'Mirtazapine does not act at β receptors; β1 is in the heart and kidney.')],
 'Mirtazapine is a non-selective antagonist at α2, α1, muscarinic and H1 receptors (the list adds 5-HT2a), acting in the central nervous system. α2 block enhances release of norepinephrine and serotonin; blocking H1 and muscarinic receptors causes drowsiness (sedation).',
 'Mirtazapine: NON-SELECTIVE α2 antagonist, α1 antagonist, Muscarinic antagonist, H1 antagonist, 5-HT2a antagonist; Enhances release of NE & 5-HT (serotonin); Blocks H1 release → drowsiness',
 cite(6))

add('adr', 'mirtazapine-edema',
 'Mirtazapine is most likely to cause peripheral edema through:',
 [('α1 block relaxing the peripheral vessels', R, 'Blocking α1 (Gq) removes the sympathetic constriction of the peripheral vessels; slide 33 and his 10/7 words give it as the cause of the edema.'),
  ('H1 block in the brain retaining fluid', W, 'H1 block in the brain (with muscarinic block) causes drowsiness, not edema.'),
  ('Muscarinic block in the gut', W, 'Muscarinic block gives xerostomia and constipation (M3), not edema.'),
  ('More norepinephrine release constricting the veins', W, 'More norepinephrine release (α2 block) is tied to hypertension, not edema.')],
 'Mirtazapine’s adverse reactions follow its receptors: drowsiness (muscarinic and H1 block), weight gain and increased cholesterol (serotonin), xerostomia and constipation (muscarinic block), peripheral edema (α1 block) and hypertension (more norepinephrine release). The α1 and norepinephrine effects pull in opposite directions, so blood pressure varies from patient to patient.',
 'α2’s located in small blood vessels cause vasoconstriction → antagonist will cause vasodilation → peripheral edema',
 cite(6), tags=['apply'],
 note='The drug list blames peripheral edema on α2 block in small blood vessels; slide 33 (“Peripheral edema — Blockade of alpha 1”) and the 10/7 lecture give α1 block. Keyed to the slide and his words.')

add('adr', 'moa-clonidine',
 'Which of the following describes the mechanism of action of guanfacine?',
 [('α2 agonist', R, 'Like clonidine, guanfacine activates α2 (Gi) in the brain and suppresses sympathetic outflow.'),
  ('α2 antagonist', W, 'Blocking α2 (mirtazapine) increases norepinephrine release; guanfacine activates α2 and suppresses it.'),
  ('α1 agonist', W, 'Activating α1 (phenylephrine) constricts vessels; guanfacine acts centrally on α2.'),
  ('Selective α1 antagonist', W, 'That is prazosin and the other -osins, which dilate by blocking α1; guanfacine lowers sympathetic outflow through α2.')],
 'The α2 agonists act in the central nervous system, where they enhance inhibition and suppress the sympathetic nervous system. Their listed adverse reactions are sedation, dry mouth, hypotension, bradycardia, sexual dysfunction, depression and constipation.',
 'Clonidine, Brimonidine, Tizanidine, Guanfacine, Dexmedetomidine: α2 agonist; CNS; Enhance inhibitory / suppress SNS',
 cite(6))

add('adr', 'clonidine-withdrawal',
 'A patient stops clonidine abruptly. Which of the following is most likely to occur, and why?',
 [('Hypertensive crisis, from up-regulated receptors', R, 'Long-term suppression makes the body up-regulate receptors; stopping abruptly lets norepinephrine flood them: a hypertensive crisis, so patients are weaned off.'),
  ('Bradycardia, from extra parasympathetic tone', W, 'Stopping clonidine removes the brake on the sympathetic system; pressure and heart rate rise.'),
  ('Rebound congestion, from down-regulated α1 receptors', W, 'That follows overuse of phenylephrine in the nose; clonidine acts on α2 in the brain.'),
  ('Orthostatic hypotension, from α1 block', W, 'That is the first-dose effect of prazosin; stopping clonidine raises pressure instead.')],
 'Clonidine activates central α2 receptors and suppresses sympathetic outflow. During treatment the receptors up-regulate, so stopping the drug abruptly can cause a hypertensive crisis.',
 'Hypertensive crisis can occur if taken off drug abruptly due to up-regulation of receptors',
 cite(6), tags=['apply'])

add('adr', 'adr-alpha2-agonist',
 'Clonidine is most likely to cause which of the following?',
 [('Sedation', R, 'α2 activation in the brain inhibits the central nervous system: sedation.'),
  ('Dry mouth', R, 'One of the most common complaints with the α2 agonists.'),
  ('Bradycardia', R, 'Less sympathetic outflow to the heart lowers heart rate.'),
  ('Hypotension', R, 'Less sympathetic outflow relaxes arteries and veins and lowers cardiac output, so blood pressure falls.'),
  ('Tachycardia and arrhythmias', W, 'Those follow from more sympathetic drive, as with cocaine and the amphetamines.'),
  ('Rebound nasal congestion', W, 'That follows overuse of phenylephrine, an α1 agonist in the nose; clonidine acts on α2.')],
 'α2 agonists suppress the sympathetic nervous system from the central nervous system. Listed reactions: sedation, dry mouth, hypotension, bradycardia, sexual dysfunction, depression and constipation (the list says through a gastrointestinal inhibitory feedback pathway → less acetylcholine).',
 'Sedation, dry mouth, hypotension, bradycardia, sexual dysfunction, depression, constipation',
 cite(6), multi=True)

add('adr', 'moa-dobutamine',
 'Which drug is a selective β1 agonist?',
 [('Dobutamine', R, 'Slide 40: selective β1 agonist (+ inotropic action and increased heart rate).'),
  ('Isoproterenol', W, 'Isoproterenol activates β1 and β2 equally (“iso” = equal), so it is not selective.'),
  ('Albuterol', W, 'Albuterol (a -terol) activates lung β2, not heart β1.'),
  ('Metoprolol', W, 'Metoprolol is selective for β1, but it blocks the receptor rather than activating it.')],
 'Dobutamine activates β1 in the heart: stronger contraction and higher heart rate. It is given intravenously for short-term cardiac decompensation; tolerance (receptor down-regulation) limits long-term use, and its major adverse reactions are tachycardia and arrhythmias. The list adds that at high dose it acts at β1 > β2 > α1, and increased renin–angiotensin–aldosterone system (RAAS) activity and central nervous system stimulation.',
 'Dobutamine: β1 agonist; LOW dose: β1 selective; HIGH dose: β1 > β2 > α1',
 cite(6))

add('adr', 'moa-metoprolol',
 'Atenolol, metoprolol and nebivolol (“MAN”) share which mechanism of action?',
 [('Selective β1 antagonist', R, 'MAN (metoprolol, atenolol, nebivolol) block β1 selectively and leave lung β2 alone.'),
  ('Non-selective β1 and β2 antagonist', W, 'That is propranolol, pindolol and timolol, which also block lung β2.'),
  ('β1, β2 and α1 antagonist', W, 'That is carvedilol and labetalol; the MAN drugs block neither α1 nor β2.'),
  ('β1 agonist', W, 'That is dobutamine, which activates β1; the MAN drugs block it.')],
 'Metoprolol, atenolol and nebivolol block β1 selectively; their listed sites are the heart, kidneys and brain. Adverse reactions follow from β1 block: decreased heart rate and contractility, bradycardia, fatigue or dizziness, decreased renin–angiotensin–aldosterone system (RAAS) activity and central nervous system (CNS) depression.',
 'Metoprolol, Atenolol, Nebivolol “MAN”: SELECTIVE β1 antagonist “β1 beta-blockers”; Heart, Kidneys, Brain',
 cite('6–7'))

add('adr', 'adr-beta1-block',
 'Atenolol is most likely to cause which of the following?',
 [('Bradycardia', R, 'Blocking heart β1 removes the sympathetic drive, so the parasympathetic takes over: slower rate and less force.'),
  ('Tachycardia', W, 'Tachycardia is a β1 agonist (dobutamine) effect; atenolol blocks β1.'),
  ('Orthostatic hypotension with reflex tachycardia', W, 'That is the α1 antagonists, which dilate veins and arteries; atenolol slows the heart instead.'),
  ('Rebound congestion', W, 'That follows overuse of phenylephrine, an α1 agonist in the nose; atenolol acts on heart β1.')],
 'Selective β1 antagonists act on the heart, kidneys and brain. Blocking β1 in the heart decreases heart rate and contractility (bradycardia); in the kidney it decreases the renin–angiotensin–aldosterone system (RAAS); in the brain it gives fatigue, dizziness and central nervous system (CNS) depression.',
 'Decreased heart rate and contractility; Fatigue / dizziness; Bradycardia; Decreased RAAS; CNS depression',
 cite('6–7'))

add('adr', 'terol-beta2',
 'Which drugs are β2 agonists?',
 [('Salmeterol', R, 'A -terol: long-acting β2 agonist (LABA).'),
  ('Formoterol', R, 'A -terol: long-acting β2 agonist (LABA).'),
  ('Albuterol', R, 'A -terol: short-acting β2 agonist (SABA), the prototype.'),
  ('Levalbuterol', R, 'A -terol: short-acting β2 agonist (SABA), an isomer of albuterol.'),
  ('Tiotropium', W, 'Tiotropium is a long-acting muscarinic antagonist, not a β2 agonist.'),
  ('Mirabegron', W, 'Mirabegron is the β3 agonist in the bladder; it is not a -terol and does not act on lung β2.'),
  ('Dobutamine', W, 'Dobutamine is the selective β1 agonist acting on the heart, not a -terol.')],
 'Every -terol is a β2 agonist: albuterol and levalbuterol are short acting (SABA), salmeterol and formoterol long acting (LABA). For this exam he needs only the class, not short versus long acting. Sites: lungs, vasculature and the central nervous system; effects: bronchial dilation, vasodilation and excitation.',
 'SABA: Albuterol (Ventolin), Levalbuterol (Xopenex). LABA: Salmeterol, Formoterol. β2 agonist',
 cite(7), multi=True, tags=['tell'])

add('adr', 'soa-beta2',
 'Albuterol is a β2 agonist. Which of the following effects is it most likely to produce?',
 [('Bronchial dilation', R, 'β2 (Gs) relaxes bronchial smooth muscle.'),
  ('Vasodilation', R, 'β2 relaxes vascular smooth muscle.'),
  ('Excitation', R, 'In the central nervous system β2 stimulates: excitation.'),
  ('Bronchial constriction', W, 'Bronchial constriction comes from M3 activation; β2 dilates.'),
  ('Bradycardia', W, 'Bradycardia comes from β1 block or M2 activation; β agonists, if anything, speed the heart.')],
 'The β2 agonists act on the lungs, vasculature and central nervous system. The listed effects are bronchial dilation, vasodilation and excitation.',
 'β2 agonist; Lungs, Vasculature, CNS; Bronchial dilation, Vasodilation, Excitation',
 cite(7), multi=True)

add('adr', 'moa-propranolol',
 'Which of the following describes the mechanism of action of propranolol?',
 [('Non-selective β1 and β2 antagonist', R, 'Propranolol binds β1 and β2 with equal affinity and no efficacy: the heart (β1) slows and the airways and vessels (β2) lose their Gs relaxation, which is why it is unsafe in asthma.'),
  ('Selective β1 antagonist', W, 'That is metoprolol, atenolol and nebivolol (MAN), which spare lung β2; propranolol blocks both.'),
  ('β1, β2 and α1 antagonist', W, 'That is carvedilol and labetalol; propranolol does not block α1.'),
  ('Non-selective α1 and α2 antagonist', W, 'That is phenoxybenzamine, an α blocker; propranolol blocks β receptors.')],
 'Propranolol blocks β1 and β2. Its listed sites are the heart, kidneys, brain, lungs and vasculature. Because it blocks β2 in the lungs it is listed as contraindicated in asthma patients, and it masks the nervousness and tremor of hypoglycemia.',
 'Propranolol, Pindolol (PARTIAL AGONIST), Timolol: NON-SELECTIVE Beta-blockers; β1 & β2 antagonist',
 cite(7))

add('adr', 'pindolol',
 'Which β blocker is a partial agonist?',
 [('Pindolol', R, 'Pindolol blocks β1 and β2 but keeps some intrinsic activity of its own: a partial agonist (“Pindolol (PA)” on slide 54).'),
  ('Propranolol', W, 'Propranolol, the prototype non-selective β blocker, is a pure antagonist with no partial agonism.'),
  ('Timolol', W, 'Timolol is a non-selective β blocker with no partial agonist activity.'),
  ('Metoprolol', W, 'Metoprolol is a selective β1 antagonist with no partial agonism.')],
 'Pindolol sits in the non-selective β-blocker row with propranolol and timolol but is marked as a partial agonist; the Exam 1 list also called it a β1 and β2 partial agonist. A partial agonist activates the receptor submaximally and competes with full agonists.',
 'Pindolol (PARTIAL AGONIST) (antagonist)',
 cite(7))

add('adr', 'group-asthma-beta-blockers',
 'Which of the following β blockers are most likely to worsen asthma?',
 [('Propranolol', R, 'Non-selective: it blocks lung β2, so the airways constrict and more β2-agonist puffs are needed.'),
  ('Timolol', R, 'Non-selective (β1 and β2): it blocks lung β2 as propranolol does.'),
  ('Carvedilol', R, 'It blocks lung β2 along with β1 and α1.'),
  ('Labetalol', R, 'It blocks lung β2 along with β1 and α1.'),
  ('Metoprolol', W, 'β1 selective: it leaves the lung β2 receptors alone, so it is the choice in asthma.'),
  ('Atenolol', W, 'β1 selective (“MAN”): lung β2 is left alone.'),
  ('Albuterol', W, 'A β2 agonist, not a β blocker: it dilates the bronchi.')],
 'The drugs that block β2 as well as β1 — propranolol, pindolol, timolol, carvedilol and labetalol — are listed as contraindicated for asthma patients (slide 59: reactive airway disease, non-selective). Blocking lung β2 means more puffs of the β2 agonist are needed to outcompete the blocker. The same non-selective drugs mask more of the warning signs of hypoglycemia (nervousness and tremor).',
 'Mask symptoms of hypoglycemia → no nervousness / tremors … Contraindicated for asthma pts',
 cite(7), multi=True)

add('adr', 'moa-carvedilol',
 'Which of the following describes the mechanism of action of labetalol?',
  [('β1, β2 and α1 antagonist', R, 'Labetalol binds β1 (heart, kidney), β2 (airways, vessels) and α1 (vessels) with affinity and no efficacy: heart rate, contractility and renin fall from the β block, and the vessels dilate from the α1 block.'),
  ('Selective β1 antagonist', W, 'That is metoprolol, atenolol and nebivolol; labetalol also blocks β2 and α1.'),
  ('Selective, reversible α1 antagonist', W, 'That is prazosin and the related -osins, which block α1 only; labetalol adds β1 and β2.'),
  ('β3 agonist', W, 'That is mirabegron, which activates bladder β3; labetalol is a blocker.')],
 'Carvedilol and labetalol block β1, β2 and α1. Their listed effects follow from β block (decreased heart rate and contractility, bradycardia, fatigue, decreased renin–angiotensin–aldosterone system (RAAS) activity) and they share the asthma contraindication and the masking of hypoglycemia with the non-selective β blockers.',
 'Carvedilol (Coreg), Labetalol (Trandate): β1 & β2 antagonist, & α1 antagonist',
 cite(7))

add('adr', 'mirabegron',
 'Which drug is a β3 agonist acting in the bladder?',
 [('Mirabegron', R, 'Mirabegron activates β3 (Gs) on bladder smooth muscle, which relaxes it so the bladder holds more urine.'),
  ('Oxybutynin', W, 'Oxybutynin relaxes the bladder by blocking M3, not by activating β3.'),
  ('Bethanechol', W, 'Bethanechol is a muscarinic agonist: it contracts the bladder through M3 (more urination).'),
  ('Tamsulosin', W, 'Tamsulosin is an α1 (α1a) antagonist acting on the urethra and prostate, not on β3.')],
 'Mirabegron activates β3 receptors in the bladder and relieves overactive bladder. The list notes it has fewer side effects than the muscarinic antagonists used for the same problem.',
 'Mirabegron: β3 agonist; Bladder; Relief for overactive bladder; Less side effects than muscarinic antagonists',
 cite(7))

add('adr', 'oab-tell-mirabegron',
 'Two drugs for overactive bladder: oxybutynin and mirabegron. Which statement tells them apart?',
 [('Oxybutynin blocks M3; mirabegron activates β3', R, 'Oxybutynin: muscarinic antagonist, more selective for bladder M3. Mirabegron: β3 agonist in the bladder.'),
  ('Oxybutynin activates β3; mirabegron blocks M3', W, 'Reversed: oxybutynin is the antimuscarinic and mirabegron the β3 agonist.'),
  ('Both block M3 in the bladder', W, 'Only oxybutynin is a muscarinic antagonist; mirabegron works through β3, so it lacks the anti-DUMBBELSS.'),
  ('Both activate β3 in the bladder', W, 'Only mirabegron is a β3 agonist.')],
 'Oxybutynin is a muscarinic antagonist (more selective toward bladder M3) and can cause anti-DUMBBELSS, especially dry mouth and constipation. Mirabegron is a β3 agonist in the bladder with fewer side effects than the muscarinic antagonists.',
 'Oxybutynin … More selective towards the M3 receptors in the bladder. Mirabegron: β3 agonist; Bladder; Less side effects than muscarinic antagonists',
 cite('4, 7', (CHO, '29')), tags=['tell'])

add('adr', 'epinephrine',
 'Which statement about epinephrine’s receptor actions is CORRECT?',
 [('β1, β2 at low dose; all at high dose', R, 'Epinephrine binds β1 and β2 with the highest affinity, so a low dose reaches them first (heart rate up, airways and vessels relaxed); as the dose rises it also fills α1 and α2 (slide 47), and the α1 constriction then dominates.'),
  ('α1 only at every dose', W, 'α1 alone is phenylephrine; epinephrine binds β1 and β2 first and reaches α only as the dose rises.'),
  ('α1 and α2 at low dose; β at high dose', W, 'Reversed: the β receptors have the highest affinity and are reached first.'),
  ('α2 only, acting in the brain', W, 'α2 agonism in the brain is clonidine and the related drugs.')],
 'Epinephrine has different affinities for the adrenergic receptors: β1 and β2 at low doses, then α1 and finally α2 as the dose rises. In blood vessels a low dose dilates (β2) and a high dose constricts (α1 overrides β2); after an α1 blocker such as prazosin, the high dose dilates instead (epinephrine reversal). Patients on an infusion must be weaned off because the receptors down-regulate.',
 'Epinephrine: β1, β2 agonist (blood vessels); Low dose: β1 & β2; High dose: everything. β2 Agonists - Epinephrine',
 cite(8, (ANS, '35, 42')),
 note='The Exam 1 drug list called epinephrine an α1, α2, β1 and β2 agonist; this list gives β1 and β2 at low dose and all receptors at high dose. Slide 47 of the adrenergic deck and the 10/7 lecture agree with the dose wording (rank: β1, β2, α1, then α2).')

add('adr', 'norepinephrine',
 'Norepinephrine has its highest affinity for which receptors?',
 [('α1 and β1', R, 'Norepinephrine binds α1 (Gq: vasoconstriction, more total peripheral resistance) and β1 (Gs: more heart rate and contractility) with its highest affinity; its affinity for β2 and α2 is lower, so it gives no bronchodilation.'),
  ('β1 and β2', W, 'That is isoproterenol, and epinephrine at low doses; norepinephrine prefers α1 and β1.'),
  ('α2 and β2', W, 'Norepinephrine can bind these, but with lower affinity.'),
  ('α1 only', W, 'α1 alone is phenylephrine; norepinephrine also raises heart rate and force through β1.')],
 'Norepinephrine binds α1 (vasoconstriction, increased total peripheral resistance) and β1 (increased heart rate and myocardial contractility) with the highest affinity; it can also bind α2 and β2. As the sympathetic neurotransmitter it also acts at presynaptic α2. Kept on long term it increases the heart’s oxygen demand and is toxic to the heart, so it is a short-term drug for shock.',
 'Norepinephrine (Levophed): α1, β1 agonist; Heart & vasculature; Increase TPR, heart rate, contractility',
 cite(8, (ANS, '13, 45')),
 note='The drug list gives norepinephrine as an α1, β1 agonist, as does slide 53 of the adrenergic deck. Slide 84 of that deck and the autonomic slides add α2 (as the neurotransmitter); on 10/7 he said it has a higher affinity for α1 and β1 than for α2 or β2 “although it can bind and activate those receptors”. Keyed to the highest affinity, so all three sources agree. The Exam 1 drug list called it an α1, α2, β1 and β2 agonist.')

add('adr', 'isoproterenol',
 'Which drug is a non-selective β1 and β2 agonist whose adverse reactions include palpitations and tachycardia?',
 [('Isoproterenol', R, 'It activates β1 and β2 equally (“iso” = equal): β2 dilates the bronchi, and β1 in the heart gives palpitations, tachycardia and arrhythmias.'),
  ('Dobutamine', W, 'Dobutamine is the selective β1 agonist; it does not act on β2.'),
  ('Phenylephrine', W, 'Phenylephrine is an α1 agonist (vasoconstriction) with no β action.'),
  ('Propranolol', W, 'Propranolol blocks β1 and β2, so it slows the heart instead of causing palpitations.')],
 'Isoproterenol activates β1 and β2 with equal affinity (“iso” = equal); its sites are the heart and lungs. β2 gives bronchodilation, but β1 gives palpitations, tachycardia and arrhythmias, which is why albuterol replaced it for asthma.',
 'Isoproterenol: β1, β2 agonist (lungs); Heart & lungs; Hyperglycemia, Palpitations, Tachycardia, Arrythmias',
 cite(8))

add('adr', 'group-alpha-block',
 'Which drugs block α1 receptors?',
 [('Terazosin', R, 'An -osin: selective, reversible α1 antagonist.'),
  ('Prazosin', R, 'An -osin: selective, reversible α1 antagonist.'),
  ('Carvedilol', R, 'A mixed β blocker: it blocks α1 along with β1 and β2.'),
  ('Mirtazapine', R, 'It blocks α1 along with α2, muscarinic and H1 receptors (hence peripheral edema).'),
  ('Phenylephrine', W, 'Phenylephrine activates α1 (an agonist), so it constricts rather than blocks.'),
  ('Selegiline', W, 'Selegiline inhibits monoamine oxidase B; it does not block α1.'),
  ('Clonidine', W, 'Clonidine activates α2 (an agonist); it does not block α1.')],
 'α1 block appears in four groups: the selective α1 antagonists (prazosin, terazosin, doxazosin, tamsulosin), phenoxybenzamine (α1 and α2, irreversible), carvedilol and labetalol (with β1 and β2), and mirtazapine (with α2, muscarinic and H1). In each case blocking α1 relaxes vascular smooth muscle, which explains the orthostatic hypotension of the -osins and the peripheral edema of mirtazapine.',
 'SELECTIVE α1 antagonist reversible … Non-selective α1 & α2 antagonist irreversible … β1 & β2 antagonist, & α1 antagonist … α1 antagonist (mirtazapine)',
 cite('5–7'), multi=True)

add('adr', 'group-beta-agonists',
 'Which drugs are β agonists?',
 [('Dobutamine', R, 'It activates β1 in the heart (Gs).'),
  ('Levalbuterol', R, 'A -terol: it activates β2 in the lungs.'),
  ('Mirabegron', R, 'It activates β3 in the bladder.'),
  ('Isoproterenol', R, 'It activates β1 and β2 equally.'),
  ('Metoprolol', W, 'It blocks β1 (MAN): an antagonist, not an agonist.'),
  ('Nebivolol', W, 'It blocks β1 (MAN): an antagonist, not an agonist.'),
  ('Labetalol', W, 'It blocks β1, β2 and α1: an antagonist, not an agonist.')],
 'The β agonists on the list are dobutamine (β1), albuterol, levalbuterol, salmeterol and formoterol (β2), mirabegron (β3), isoproterenol (β1, β2) and epinephrine (β1, β2 at low dose). Pindolol is listed with the β blockers although marked as a partial agonist.',
 'Dobutamine: β1 agonist. SABA/LABA: β2 agonist. Mirabegron: β3 agonist. Isoproterenol: β1, β2 agonist',
 cite('6–8'), multi=True)

# ======================= RAAS (raas) =======================
# Verified 10/8 against PCOL-RAAS_26s.pdf and the 10/8 transcript: every item
# quotes him, cites list page + deck slides + transcript 10/8, source 'both'.
# Where the list disagrees, the slide/lecture is keyed and the item has a note
# (see CONFLICTS).  No RAAS item is removed: every drug in the section was taught.
def raas(*a, **k):
    qid = add(*a, **k)
    qs[-1]['source'] = 'both'
    return qid

raas('raas', 'aliskiren',
 'Which of the following describes the mechanism of action of aliskiren?',
 [('Selective, reversible renin inhibitor', R, 'Aliskiren binds plasma renin with high affinity and blocks it reversibly; renin is the first, rate-limiting step of the pathway.'),
  ('Angiotensin-converting enzyme inhibitor', W, 'That is captopril, lisinopril and the other “-prils”, which act one step later, on ACE.'),
  ('Angiotensin II (AT1) receptor blocker', W, 'That is losartan, valsartan and the other “-sartans”, which act at the end of the cascade, on the receptor.'),
  ('Mineralocorticoid receptor antagonist', W, 'That is spironolactone and eplerenone, which block aldosterone in the kidney.')],
 'Aliskiren is the renin inhibitor: it binds plasma renin with high affinity (enough to work despite a bioavailability of about 2 to 3%) and blocks it reversibly. Renin is the rate-limiting enzyme of the renin–angiotensin–aldosterone system, so everything downstream falls: angiotensin I, angiotensin II, AT1 and AT2 activation, total peripheral resistance and aldosterone.',
 "The first one over here is gonna be alicain, and this is gonna be easier for you to remember because you tell it's an antagonist to the renin enzyme, right? … So we can predict that this drug can reversibly inhibit that rest system.",
 f'{LIST} page 8; {RAAS} slides 4, 8; transcript 10/8')

raas('raas', 'acei',
 'Which of the following describes the mechanism of action of lisinopril?',
 [('Reversible angiotensin-converting enzyme inhibitor', R, 'Every “-pril” selectively and reversibly inhibits ACE, which converts angiotensin I to angiotensin II and breaks down bradykinin.'),
  ('Reversible angiotensin II type 1 (AT1) receptor blocker', W, 'That is losartan and the other “-sartans”, which block the receptor instead of lowering angiotensin II.'),
  ('Selective renin inhibitor', W, 'That is aliskiren, which acts one step earlier, on renin.'),
  ('Selective β1 blocker in the kidney', W, 'That is metoprolol, which lowers renin production through β1 on the juxtaglomerular cells; lisinopril acts on ACE.')],
 'Lisinopril, like every “-pril” (captopril, enalapril, benazepril, quinapril, ramipril), inhibits angiotensin-converting enzyme (ACE) selectively and reversibly. Primary effect: angiotensin I is not converted to angiotensin II, so total peripheral resistance, Na+ and water retention and aldosterone fall. Secondary effect: ACE no longer breaks down bradykinin, a potent vasodilator.',
 "So the mechanism of action of all the ACE inhibitors, so you just need to know one is gonna be to inhibit the conversion of N1 into H2, OK, so that's gonna be the primary. … so it doesn't matter what pril you have, that's gonna be an ACE inhibitor.",
 f'{LIST} page 9; {RAAS} slides 9–12; transcript 10/8',
 note='The drug list adds a “bonus 1” (angiotensin I → angiotensin 1-7 → AT2) and says most ACE inhibitors are prodrugs. Angiotensin 1-7 was not taught on 10/8; he named captopril and lisinopril as the active ones and said only the mechanism of action is needed. Neither is asked.')

raas('raas', 'acei-cough',
 'The dry cough of enalapril, an angiotensin-converting enzyme (ACE) inhibitor, comes from:',
 [('ACE no longer breaking down bradykinin', R, 'ACE is the enzyme that breaks bradykinin down; with ACE inhibited, bradykinin accumulates in the airway and the dry cough follows, the most common adverse effect of the class.'),
  ('Angiotensin II activating AT1 in the airway', W, 'ACE inhibitors lower angiotensin II, so AT1 activation falls; the cough comes from bradykinin.'),
  ('Aldosterone rising and retaining sodium', W, 'ACE inhibitors lower aldosterone (less angiotensin II on AT1), and aldosterone has no part in the cough.'),
  ('β2 receptors in the lungs being blocked', W, 'ACE inhibitors act on an enzyme, not on β2 receptors; the cough comes from bradykinin.')],
 'Dry cough is the most common adverse effect of angiotensin-converting enzyme (ACE) inhibitors: 5 to 20% of patients, usually between 1 week and 6 months, from accumulation of bradykinin, which ACE normally breaks down. Most patients get past it; those who cannot tolerate it can switch to another class, such as an angiotensin II receptor blocker.',
 "Do you know what is the most common side effect associated with ACE inhibitors? That dry cough. … And then if you can't tolerate that, then you can go to a different class, right?",
 f'{LIST} page 9; {RAAS} slides 12, 19; transcript 10/8', tags=['apply'])

raas('raas', 'arb',
 'Which of the following describes the mechanism of action of losartan?',
 [('Reversible angiotensin II (AT1) receptor blocker', R, 'Any “-sartan” is an ARB (angiotensin II receptor blocker): a reversible, selective AT1 antagonist.'),
  ('Reversible angiotensin-converting enzyme inhibitor', W, 'That is the “-prils” (captopril, lisinopril and others).'),
  ('Selective renin inhibitor', W, 'That is aliskiren, which acts on the first, rate-limiting enzyme; losartan blocks AT1 at the end.'),
  ('Mineralocorticoid receptor antagonist', W, 'That is spironolactone and eplerenone, which block aldosterone in the kidney; losartan blocks the angiotensin II receptor.')],
 'Losartan, valsartan, olmesartan, telmisartan and irbesartan are angiotensin II receptor blockers (ARBs): reversible, selective AT1 antagonists with about 10,000-fold higher affinity for AT1 than for AT2. Blocking AT1 lowers total peripheral resistance, Na+ and water retention and aldosterone; angiotensin II, which rises, then activates AT2, which opposes AT1. Losartan is active, and its metabolite EXP 3174 is active too.',
 "So as long as you know one, you know them all, and those drugs are directly binding and inhibiting the AT1 receptor and thus preventing the binding of angiotensin 2.",
 f'{LIST} page 9; {RAAS} slides 4, 13–14; transcript 10/8', dupOf='PE2-072')

raas('raas', 'acei-vs-arb',
 'Which adverse reactions are more common with ACE (angiotensin-converting enzyme) inhibitors than with angiotensin II receptor blockers (ARBs)?',
 [('Dry cough', R, 'From accumulation of bradykinin; more with ACE inhibitors than with ARBs or renin inhibitors.'),
  ('Angioedema', R, 'Also a bradykinin effect of ACE inhibitors; a patient with angioedema on an ACE inhibitor can try an ARB.'),
  ('Hyperkalemia', W, 'Shared by the renin inhibitor, the ACE inhibitors and the ARBs.'),
  ('First-dose hypotension', W, 'Shared by the renin inhibitor, ACE inhibitors and ARBs, which all lower angiotensin II action; not specific to ACE inhibitors.'),
  ('Fetopathic potential', W, 'Shared by all three classes that act on the cascade; not specific to ACE inhibitors.')],
 'Only ACE inhibitors raise bradykinin, and two adverse reactions follow from it: dry cough and angioedema (swelling of the lips, face and airway). Hyperkalemia, first-dose hypotension and fetopathic potential are shared by the renin inhibitor, the ACE inhibitors and the ARBs.',
 "Now with the ACE inhibitors we have two side effects that seem to be more common associated with it because of the bradykinin. One is the dry cough that is more with the ACEs than you would get with the ARBs or the RAI inhibitors, and the other one is angioedema.",
 f'{LIST} page 9; {RAAS} slide 19; transcript 10/8', multi=True, tags=['tell'], dupOf='L12-049',
 note='The drug list gives angioedema for the ARBs (and aliskiren) and only dry cough as ACE-specific. Slide 19 puts both dry cough and angioedema under ACE inhibitors, and on 10/8 he called both more common with ACE inhibitors because of bradykinin. Keyed to the slide and lecture.')

raas('raas', 'spironolactone',
 'Which statement about spironolactone and eplerenone is CORRECT?',
 [('They block the mineralocorticoid receptor', R, 'They are mineralocorticoid receptor (aldosterone) antagonists and potassium-sparing diuretics, acting at the late distal tubule and collecting duct.'),
  ('They inhibit renin in the blood stream', W, 'That is aliskiren; spironolactone and eplerenone act at the end, on the aldosterone receptor in the kidney.'),
  ('They block AT1 receptors in the blood stream', W, 'That is the angiotensin II receptor blockers; spironolactone blocks the receptor aldosterone uses.'),
  ('They cause hypokalemia', W, 'They spare potassium; hyperkalemia is the expected reaction.')],
 'Spironolactone and eplerenone are mineralocorticoid receptor (MR) antagonists, also called aldosterone antagonists or potassium-sparing diuretics. Aldosterone acts on this nuclear receptor to make more Na+ channels, K+ channels and Na+/K+-ATPase pumps; blocking it means Na+ is lost and K+ is kept. Reactions: hyperkalemia, gastrointestinal effects (diarrhea), drowsiness, and with spironolactone (not eplerenone, the more kidney-selective MR blocker) gynecomastia and impotence in men.',
 "And then we have over here spironolactone, which is our aldosterone antagonist, also known as MR antagonist or potassium sparing diuretics.",
 f'{LIST} page 9–10; {RAAS} slides 20–22; transcript 10/8')

raas('raas', 'group-hyperkalemia',
 'Which of the following may cause hyperkalemia?',
 [('Ramipril', R, 'An angiotensin-converting enzyme (ACE) inhibitor: hyperkalemia, more so with renal dysfunction.'),
  ('Valsartan', R, 'An angiotensin II receptor blocker (ARB): hyperkalemia.'),
  ('Eplerenone', R, 'A mineralocorticoid receptor antagonist (potassium-sparing diuretic): hyperkalemia.'),
  ('Aliskiren', R, 'The renin inhibitor can also cause hyperkalemia, like the ACE inhibitors and ARBs.'),
  ('Excess aldosterone', W, 'Aldosterone is the potassium-wasting hormone: more aldosterone means more K+ loss.')],
 'The potassium-sparing diuretics (spironolactone, eplerenone) cause hyperkalemia, and so can the angiotensin-converting enzyme (ACE) inhibitors, the angiotensin II receptor blockers (ARBs) and the renin inhibitor aliskiren, more so with renal dysfunction. Aldosterone does the opposite: it retains Na+ at the cost of K+.',
 "But remember that both the ACEs, the ARBs, and the RAIN inhibitors can also cause hyperkalemia. That can be even more predominant if you have renal dysfunction.",
 f'{LIST} page 8–10; {RAAS} slides 19–22; transcript 10/8', multi=True, dupOf='PE2-056',
 note='The drug list does not give hyperkalemia for aliskiren; slide 19 (“Adverse Effects (Ri, ACEi & ARBs)”) and his 10/8 hyperkalemia poll (key: all of the above) include it. Keyed to the slide and lecture. Metoprolol, the distractor in the list-only version, was replaced: hyperkalemia was not discussed for it.')

raas('raas', 'metoprolol-renin',
 'Metoprolol lowers renin–angiotensin–aldosterone system (RAAS) activity by:',
 [('Blocking renal β1, so less renin is made', R, 'A selective β1 blocker: on the juxtaglomerular cells this suppresses renin production.'),
  ('Inhibiting angiotensin-converting enzyme', W, 'Inhibiting ACE is the “-prils”, one enzyme later; metoprolol acts upstream, on the β1 (Gs) signal that releases renin.'),
  ('Blocking the mineralocorticoid receptor', W, 'Blocking the mineralocorticoid receptor is spironolactone and eplerenone, at the end of the cascade; metoprolol acts on β1 in the kidney, upstream of aldosterone.'),
  ('Inhibiting renin directly in the blood stream', W, 'Direct renin inhibition is aliskiren; metoprolol lowers renin release through β1 and does not inhibit renin itself.'),
  ('Abolishing renin release', W, 'The macula densa (sodium) and baroreceptor controls remain, so renin is suppressed, not abolished.')],
 'Metoprolol is a selective β1 antagonist; all β blockers block β1 and so can lower renin production. Blocking β1 on the juxtaglomerular cells suppresses renin, but the macula densa and intrarenal baroreceptor controls remain, so renin is not abolished. Less renin means less angiotensin I, angiotensin II and aldosterone.',
 "And by blocking the beta ones in the kidney, you're also gonna decrease renin production, right? You're not gonna abolish because you you have the sodium component and the, the barrel receptor component, but you can suppress it.",
 f'{LIST} page 10; {RAAS} slides 7, 24–25; transcript 10/8', tags=['apply'],
 note='The drug list says “Less renin production → no RAAS pathway”; on 10/8 he said renin is suppressed, not abolished. Keyed to the lecture.')

# --------------------------------------------------------------------------
# Transcript 10/5 (NMJ deck end + whole cholinergic deck, drug by drug).
# Every NMJ / cholinergic item he discussed gets his words as its quote,
# '; transcript 10/5' in its cite and source 'both'.  Quotes are verbatim from
# the transcript file (its spellings kept, e.g. "karate" for curare); ' … '
# joins separate spans.
# --------------------------------------------------------------------------
TQ = {
 'DL2-001': "Now, this group is gonna be divided in two different categories, depolarizing, which is the same thing as an agonist, it is activating the receptors, and non-depolarizing, which is gonna be the antagonist. … Acetylcholine is an agonist, but it's broken down very quickly.",
 'DL2-002': "So what is the mechanism of action for Chantix? So it's a partial agonist to what? The alpha 4, beta 2, nicotinic, what type of nicotinic receptor? And for what neuronal.",
 'DL2-003': "If it's neuronal, that should be a key that the site of action that drugs where in the brain.",
 'DL2-004': "As such, some of the side effects are gonna be where in the brain, depression, lack of being able to sleep because you are activating the receptors … Uh, there's also some GI side effects. Uh, I don't think if I listed for you guys, but flatulence is a complaint for the patients. They get a lot of gas.",
 'DL2-005': "You must know that a sucycholine is an agonist that depolarize or open those ion channels. That's the mechanism of action.",
 'DL2-006': "And the first one is that opening of all the receptors. That's called phase one. And then if it stays around longer, now it actually can get lodged inside of that channel. And that will be a phase 2. Now it's blocking anything from going through.",
 'DL2-007': "so they may get hyperkalemia … So patients can get actually hyperthermia. They get too hot, right, because they can't, their muscles. … so your blood pressure is gonna go up, hypertension, and your heart is gonna be fighting between the parasympathetic and the sympathetic … And patients actually complain of uh muscle pain, myalgia",
 'DL2-008': "So if you infuse for a longer period of time, you're gonna start to open those nicotinic receptors in the ganglia, which is gonna increase your parasympathetic and sympathetic at the same time.",
 'DL2-009': "Uh, this is what I was telling you about that malignant hyperthermia. Their, their body pressure gets really, really high, uh, especially if you combine with an anesthetic that put them to sleep, such as halotane.",
 'DL2-010': "But for our purpose on exam two, all I need you to know is that any karate-like drug is what? A competitive, reversible NM antagonist, and by blocking the NM, what are you gonna get? Paralysis, right?",
 'DL2-011': "However, if you know that it is a C U R in the middle, it doesn't matter if it's vecuronio, Rocuronio, Pencuronio. They're all the same.",
 'DL2-012': "If a patient is administered Rocuronium. Which of the following is most likely to occur? … So what we have over here is paralysis. That's always going to happen.",
 'DL2-013': "The key thing for you to remember is these drugs don't cross the blood brain barrier. They have no effect on memory or putting your patient to sleep. They just paralyze your patients.",
 'DL2-014': "So one over here, they're both reversible, right, but physostigamine, it crosses the brain, the blood vein barrier, penetrates the blood vein barrier, as neostigimine or pyredos stigmine do not cross the blood vein barrier.",
 'DL2-015': "So, uh, Pfizostigamine typically is gonna be used for as an antidote if somebody has this, uh, you know, overdose on, say, atropine",
 'DL2-016': "physostigamine, it crosses the brain, the blood vein barrier, penetrates the blood vein barrier, as neostigimine or pyredos stigmine do not cross the blood vein barrier. … For our exam purpose, I only need you to know rivastigamine and donepezil … And those drugs are extremely lipid soluble. They will get to the brain",
 'DL2-017': "as neostigimine or pyredos stigmine do not cross the blood vein barrier. … But for myasthenia gravis patients, let's keep the one that stays in the periphery",
 'DL2-018': "So neo stigamine, which does not cross the blood brain barrier but can increase the levels of acetylcholine in the synapse of your skeletal muscle, would give you a better chance of outcompeting karate and regain some movement for your friend. Yes. I have a question similar to this in the exam every year, and about 30% of the class misses it.",
 'DL2-019': "So for our purpose on the exam, I'm not too worried about androfomia, right? What I worry about is the one that you're gonna be dispensing to your patients.",
 'DL2-020': "So what kind of side effects do you expect this drug to produce? Dumbbells across the border, right? … So diarrhea, urination, meiosis, bronchial constriction, bradycardia, emesis, which is the same thing as vomiting, lachrymation, salivation, and stimulation of the brain",
 'DL2-021': "So what we can do is we can get echothiofate. … Those are irreversible antagonists to the acetylchonasterase enzyme.",
 'DL2-022': "Uh, as a side effect over here, right, it's gonna cause some of meiosis, blurred vision, because your pupils are gonna get smaller. You can't help that. You can get the the lachrymation. Anything that you put in the eye is gonna sting, it's gonna cause a little bit of uh redness to the eye.",
 'DL2-023': "So Botox is an enzyme that breaks down the snare protein, and if you don't have the snare protein, your vesicles can't bind properly and thus you can't release the cetylcholine.",
 'DL2-024': "Now, the key for you in the exam is anytime you see a drug that has a stickyine in it, you know it has to do what with the pseudocholinesterase enzyme. … and rivasciamine is an antagonist to the psytocholesterase enzyme.",
 'DL2-025': "Pennyline is a partial agonist to the NN receptor. Succylcholine is an agonist to the nicotinic receptor. … Acetylcholine is an agonist, but it's broken down very quickly.",
 'DL2-026': "Well, for these drugs, all of them are gonna be non-selective agonists to the M1s, M2s, and M3s. … They're all reversible, so they're all competitive, they're gonna bind, and they're gonna come off.",
 'DL2-027': "So, I have over here methylcholine, carbacol, Bethenacol, so they all have that call for cholinergic, right? … but for our purpose on the exam, I'm gonna expect you to know pilocarpine as one of the two, OK?",
 'DL2-028': "I don't care if you know that it is an aure, that is not hydrolyzed, that's mad Kim kind of stuff, right?",
 'DL2-029': "What I need you to know is that it does not bind or activate the nicotinic receptors. It only has affinity for the muscarinics.",
 'DL2-030': "So when we give an agonist, we're gonna produce what the dumbbells, right? We're gonna increase motilage in tone, so diarrhea, cramping, increased urination, uh, meiosis, which makes your pupil small, bradycardia, bronchial constriction, emesis",
 'DL2-031': "So when you see drugs like atropine with a trope, what you should be thinking about, those are non-selective muscarinic antagonists that is going to block the M1s, the M2s, and the M3s everywhere else. … This drug is going to be also reversible as well.",
 'DL2-032': "The anti-dumbbells, if it is for diarrhea, you get constipation. … Meiosis, you get the midriasis. Your pupils dilate, instead of getting the bronchial constriction, you get bronchial dilation. You can't cry. You can't sweat, and you're gonna go sedated.",
 'DL2-033': "So if I block the M2s, now the sympathetic is unopposed, I'm going to get what? tachycardia.",
 'DL2-034': "You wanna give to pm to break some of those bonds, but it can't stop the dumbbells, right? So how can we manage the dumbbells? By giving atropine.",
 'DL2-035': "We also have the scopolamine, which is a non-selective muscarin. That one is really non-selective. That not only blocks all the muscarinics, but also histamine and serotonin receptors.",
 'DL2-036': "Typical typically people use dromamine or scopolamine for motion sickness. … You're drowsy, but you have to take about 3 hours before you get on the boat",
 'DL2-037': "Uh, we can also use an analog of atropine called benztropine. This is a drug used for treatment of Parkinson's disease. … benzotropine is more selective to the beta 1s in the to the M1s in the brain, and it's gonna have less of those anti-dumbbells that you can get, uh, someplace else.",
 'DL2-038': "Well, we know that the sympathetic cause pupil dilation. The parasympathetic cause pupil constriction. … So by blocking those M3s, I'm gonna get, instead of pupil constriction, I'm gonna get pupil dilation, also known as madriasis.",
 'DL2-039': "So we have, for example, ipratropium, that's the short acting called SAA, right? Or the teotropin-like drugs, which are called the lemmas.",
 'DL2-040': "The ipratropium and the tiotropium are less selective, but what we have done for them is change their chemical structure so that they have very low bioavailability, so they stay primarily within the lungs. So even though they can affect the M2s or the M3s, it's very likely, unlikely because they don't get systemic.",
 'DL2-041': "And we have two drugs, the clinidiums in the bottom. Those are really long acting. … So they have a very high tight binding, so a very high affinity, and they're more selective to the M3s.",
 'DL2-042': "So for example, if your patient has COPD and they use an inhaler, where do you want the drug to be at? In the lungs. … so that they have very low bioavailability, so they stay primarily within the lungs.",
 'DL2-043': "So by giving this muscarinic antagonist and blocking the M3s in the bladder, we're gonna relax the bladder so you don't have that urgency of having to go potty all the time. … these drugs, they are designed, bless you, to be more selective to the M3s in the bladder",
 'DL2-044': "Now, oxybutynin over here, uh, when we look at their anti-muscarin effect, they are less selective. They can affect the M1s and they can affect the M3s. What effect they would have by affecting the M1s? What would be the site of action? The brain, right? So they'll cause sedation.",
 'DL2-045': "If I give enough of VESIcare, I'm gonna get all the anti-dumbbells.",
}

# His exam-scope statements on 10/5 that take items out of the bank.  The item
# --------------------------------------------------------------------------
# Transcript 10/6 (adrenergic deck slides 1–32).  Released adrenergic items get
# his words as their quote, the deck slides and '; transcript 10/6' in the cite,
# and source 'both'.  Quotes are verbatim from the transcript file (its spellings
# kept); ' … ' joins separate spans.
# --------------------------------------------------------------------------
TQ6 = {  # concept: (deck slides, quote)
 'moa-phenylephrine': ('9, 17–18', "on the selective side, I have phenyphrine as a selected alpha 1 agonist. Pheenyphrine sounds like epinephrine, norepinephrine, so you know it's affecting the alpha 1 receptor in a way. … Yes, it's an agonist to the alpha 1, so it's gonna activate it and it's gonna activate the GQ pathway which is gonna increase calcium inside of those smooth muscles which leads to vasoconstriction, right."),
 'adr-phenylephrine': ('18', "And then there are some side effects associated with that, which of course if you put anything in the eye, it's going to cause some burning, blurred vision, uh, you may have rebound congestion. As such, if you read in the back of the box, it tells you you don't use for more than 3 days."),
 'moa-cocaine': ('10', "So cocaine is a reuptake inhibitor. This drug blocks the net transporter, and if I block the net transporter, what is going to happen to the levels of norepinephrine? Would increase, which means is it's gonna cause what activation of those postsynaptic receptors, right?"),
 'moa-amphetamine': ('11', "So they do not work typically by binding and activating the receptors. They are indirectly enhancing the release, so they stimulate the release of catecholamine, such as norepinephrine, serotonin, and dopamine, OK?"),
 'phenelzine': ('14–15', "We have the non-selectives, and I picked phenelzine as our prototypical drug. This drug is an irreversible antagonist, which means is, once you bind that enzyme, your body has to make new ones. … you have the inability to break down that dietary tyramine that you're consuming, and those fermented foods have high levels of tyramine, and that can cause what is called a hypertensive crisis."),
 'mao-tell': ('14–15', "And then we have a better MAO inhibitor, uh, selegiline, which is selective to the MAOB. … So there is no cheese effect with the selective irreversible MAOB inhibitors in that process."),
 'group-indirect-reuptake-release': ('9', "The other ones over here that are indirectly we have the amphetamine-like drugs. … We have drugs like cocaine that are used recreationally … And then we have some of the MAO inhibitors that by blocking the enzyme that breaks down catecholamines, we can increase the levels in the brain"),
 'moa-prazosin': ('27–28', "So this is a reversible antagonist that is highly selective to the alpha ones. … For our exam purpose, all I need to know if you see a drug with OC is a selective alpha-1 antagonist."),
 'adr-alpha1-block': ('30', "So we have that first dose effect that is gonna cause the reflex tachycardia because your barrels are gonna sense that your blood pressure is too low. You can't get enough blood to the heart, not enough blood to the head."),
 'mirtazapine': ('31–32', "Furthermore, this drug blocks histamine and muscarinic type one in the brain. What is the side effect of having a drug that blocks the muscarinic and the histamine receptors? Sedation, right?"),
 'moa-clonidine': ('21–22', "So here are our list for our alpha 2 agonists, but if you know clonidine, most of these drugs when needine, it's gonna be an alpha 2 agonist. … we add the Intuniv, which is a similar drug to it"),
 'clonidine-withdrawal': ('26', "So what is the one education point that you have to make to your patients? You got to wean yourself off because if you go cold turkey, you got all these receptors, now norepinephrine is flowing like there's no tomorrow, and you go into a hypertensive crisis, right?"),
 'adr-alpha2-agonist': ('26', "So when it comes to side effects, the most common side effects with this drug can be sedation because you're inhibiting the CNS. Patients may complain of nightmares and maybe depression. Dry mouth is very common. … lower blood pressure, lower heart rate, so hypertension and bradycardia can be severe if the dose is too high."),
 'group-alpha-block': ('7, 27, 31', "Carvedilol is a non-selective beta blocker, right? And carvedilol can not only block the beta ones and the beta 2s, but they can also block the alpha ones. … Mirtazapine is our alpha-2 antagonist, but also can block H1s, it can block muscarinics, and it can block alpha-1s."),
}
NOTE6 = {
 'adr-phenylephrine': 'The drug list gives the cause of rebound congestion as receptor down-regulation; in lecture he gave the warning (do not use for more than 3 days) but not the cause. Not keyed.',
 'moa-cocaine': 'The drug list says cocaine is “used with lidocaine to control arrythmias (Na+ channel blocker)”. On 10/6 he said the opposite: cocaine (or epinephrine) is added to lidocaine as a vasoconstrictor to decrease bleeding and keep lidocaine from reaching the heart, where it can cause arrhythmias. Not asked here (uses are not tested); see L10-022.',
 'mao-tell': 'The drug list adds rasagiline as a second selective MAO-B inhibitor; the deck and the 10/6 lecture name only selegiline (“low doses”), so rasagiline is not asked.',
 'group-indirect-reuptake-release': 'Rasagiline (drug list only) was replaced by selegiline, the MAO-B inhibitor he taught on 10/6.',
 'mirtazapine': 'The drug list ties drowsiness to H1 block; on 10/6 he named histamine and muscarinic block for the sedation (slide 33 also lists “Blockade of Muscarinic & Histamine (H1)”). H1 is keyed; muscarinic is not among the options.',
 'moa-clonidine': 'Guanfacine does not end in -idine; on 10/6 he named it (as Intuniv) “a similar drug to it” (clonidine). For the exam he focuses on clonidine as the prototype.',
 'group-alpha-block': 'Carvedilol was named on 10/6 as an example on the MAP-equation slide and taught on 10/7 with labetalol as a β1, β2 and α1 blocker (slide 54). Phenoxybenzamine (irreversible α1 and α2, taught 10/7) is not among the options.',
}

# --------------------------------------------------------------------------
# Transcript 10/7 (adrenergic deck slides 33–85: mirtazapine's adverse reactions,
# phenoxybenzamine, β receptors, epinephrine, norepinephrine, β blockers, nitric
# oxide).  Same treatment as TQ6, cite '; transcript 10/7'.  Quotes verbatim.
# --------------------------------------------------------------------------
TQ7 = {  # concept: (deck slides, quote)
 'phenoxybenzamine': ('34–35', "This is an irreversible non-selective alpha 1, alpha 2 adrenergic receptor antagonist, which means it's going to form covalent bonds. … So by permanently blocking with covalent bonds, that means that I can produce all the epi and norepinephrine that I want, I can't outcompete those because I'm covalently bound to it."),
 'phenoxybenzamine-gi': ('36–38', "Typically, the sympathetic inhibits the parasympathetic by releasing norepinephrine, which would bind to the alpha-2 receptor on the parasympathetic nerve. Alpha 2s are G alphai, which means they're gonna be inhibitory. … However, phenoxybenzamine is an irreversible alpha 2 antagonist. So if I block that, I take away the inhibition. Now too much parasympathetic tone, cramping, diarrhea, and so on."),
 'mirtazapine-edema': ('33', "and uh you can get peripheral edema by blocking the alpha-1s, but that can be overcome by increase of the sympathetic and norepinephrine which causes increase in blood pressure. So it varies from patient to patient."),
 'moa-dobutamine': ('40–41', "We can activate the system through a selective beta1 ago agonist, such as dobutamine. This is an IV drug. We're really going to use this drug in a very, uh, you know, ICU ER situation."),
 'moa-metoprolol': ('54', "How about if we spell man. Man, right? So, we have metoprolol, atenolol, and nabivolol. Those are gonna be your beta one selectives, right?"),
 'adr-beta1-block': ('56–59', "So if I block the ability of my norepinephrine to bind and activate the beta ones, because all beta blockers blocks beta ones, who's gonna take over? Parasympathetic. So you're gonna get what? Bradycardia, right?"),
 'terol-beta2': ('43', "If you know that a terol is a beta2 agonist, that's good for me. It doesn't matter if it's short acting or long acting. That's not the point over here. The point over here is for you to identify. Which of these is a beta2 agonist? OK."),
 'soa-beta2': ('42', "All right, so in the vascular and bronchius moo muscle, beta 2s are gonna cause dilation. In the CNS it's gonna stimulate."),
 'moa-propranolol': ('54', "And then you know that your propranolol, pinolol is your beta 1, beta 2, and then your carvedilol, labetalol is your beta 1, beta 2, and alpha 1, right?"),
 'pindolol': ('54, 59', "I also include Pinool because you already kind of learned about that, right? That's the partial agonist that we talked about back in for exam one."),
 'group-asthma-beta-blockers': ('54, 59', "If you have a beta blocker that is non-selective and we're blocking the beta 2, it's going to require more puffs of your saba or your laba to outcompete the beta blocker"),
 'moa-carvedilol': ('54', "I would like for you to know about labetalol and carvedilol. Those are mixed beta blockers. They're gonna block beta ones, beta2s, and alpha ones."),
 'mirabegron': ('44', "The beta 3s, there's only one drug over here, uh, mitaegron, and this is a beta 3 selective agonist."),
 'oab-tell-mirabegron': ('44', "This drug is more selective to the beta 3s in the bladder and thus doesn't have the side effects of the antimuscarinics, right, like atropine or trospium or VESIcare and all those drugs"),
 'epinephrine': ('47', "At low doses, uh, epinephrine has the highest affinity for the beta 1 and the beta 2 receptor. … So, the, the, the rank of affinity is gonna be beta one beta choose, alpha one, and then alpha 2."),
 'norepinephrine': ('53', "All right, so norepinephrine is different than Api because norepinephrine appears to have a higher affinity for the beta ones and the alpha ones, OK, than it does for the beta 2s or the alpha 2s. Although it can bind and activate those receptors."),
 'isoproterenol': ('45', "So this is a non-selective beta 1, beta2 agonist. So iso equal, right, equal affinity and efficacy for the beta 1s and the beta 2s. … Yeah, it produced a beautiful bronchodilation, but also the palpitation and tachycardia and arrhythmias"),
 'group-beta-agonists': ('40–45', "So the easiest part for you is that it doesn't matter if it's a beta 1, a beta 2, or beta 3, they are all linked to GS, which means they're going to stimulate."),
 'moa-nitrates': ('62, 67', "It's either nitroglycerin or nitro pruide, so they are what we call nitric oxide donors. As these drugs get metabolized, they give away nitric oxide, and nitric oxide can then go and do its business, OK."),
 'moa-pde': ('68–74', "So what do you think is going to happen if I give a drug that blocks the PDE? What is going to happen to the potency of nitric oxide? It's gonna increase."),
 'group-cgmp': ('67–74', "I need you to know that if you either activate the M3s on the endothelium or if you take nitroglycerin, you're going to be either producing nitric oxide, and nitric oxide is a powerful vasodilator because it activates the solublegla cyclase and produces cyclic GMP."),
}
NOTE7 = {
 'phenoxybenzamine': 'The drug list adds “longer duration of action (irreversible → highest affinity for α1)”; slides 34–38 do not say it, and on 10/7, when a student said he had stated that phenoxybenzamine works on α1 better than α2, he answered “I don’t recall saying that.” Not keyed.',
 'moa-dobutamine': 'The drug list’s dose wording (low dose β1 selective; high dose β1 > β2 > α1) is not on slides 40–41 and he did not say it; the stem asks only for the selective β1 agonist (slide 40).',
 'terol-beta2': 'Rewritten from “Which drugs are long-acting β2 agonists (LABA)?”: on 10/7 he said short versus long acting is not the point for this exam. He also called albuterol a partial agonist and salmeterol and formoterol full agonists; not asked.',
 'moa-propranolol': 'The drug list says propranolol is given at low dose for anxiety by targeting β1 in the brain; on 10/7 he explained the anxiety effect through β2 in the central nervous system (positive feedback on norepinephrine release). Not asked here; L11-043 keys his version.',
 'pindolol': 'On 10/7 he said partial agonists were covered for Exam 1 and will not be discussed much for this exam.',
 'group-asthma-beta-blockers': 'Rewritten from the list’s pairing of asthma and hypoglycemia: on 10/7 he said every β blocker masks the tachycardia of hypoglycemia, and the non-selective ones also mask tremor and nervousness. Timolol is on the list and on slide 54 (non-selective) but he did not name it on 10/7.',
 'isoproterenol': 'Hyperglycemia (drug list) is not on slide 45 and he did not mention it; it is no longer in the stem.',
 'group-beta-agonists': 'Pindolol, a partial agonist that he says can “behave like an agonist and behave like an antagonist”, was replaced by metoprolol among the distractors.',
 'moa-nitrates': 'The drug list gives the site of action as “Endothelium of blood vessels (M3)”; on 10/7 he said the nitric oxide from nitroglycerin bypasses the endothelial M3 and NOS steps and goes straight to soluble guanylyl cyclase in the smooth muscle. The M3 site is not keyed.',
 'group-cgmp': 'Bethanechol was replaced by albuterol among the distractors: on 10/7 he taught that a muscarinic agonist acting on endothelial M3 makes nitric oxide and raises cGMP.',
}
# Released by the 10/7 lecture: every adrenergic item still held, and the three
# nitric-oxide / PDE items (NO_RELEASED; they post once 'no' leaves HELD).
NO_CONCEPTS = {'moa-nitrates', 'moa-pde', 'group-cgmp'}
NO_RELEASED = {'moa-nitrates', 'moa-pde', 'group-cgmp'}
ADR_RELEASED |= set(TQ7) - NO_CONCEPTS

# stays in the generator so later ids do not shift; it is not posted.
SCOPE = [
 ('Brand names', "Uh, you don't need to know brand names for the exam, just generic", 'No stem or option names a brand.'),
 ('Use', "I'm not testing you on the use. I'm testing you on the mechanism of action, the site of actions, and the effects this drug is gonna produce, OK?", 'Use items kept only where he asked them himself (curare reversal with neostigmine, physostigmine for atropine overdose, atropine for organophosphate poisoning).'),
 ('Curare-like drugs', "But for our purpose on exam two, all I need you to know is that any karate-like drug is what? A competitive, reversible NM antagonist, and by blocking the NM, what are you gonna get? Paralysis, right?", 'DL2-012 rewritten to his rocuronium question (paralysis); drug-specific reactions kept as teach only.'),
 ('Half-lives of curare-like drugs', "Again, I'm not asking you to know the half-life of these drugs, this is just for information.", 'Not asked.'),
 ('Edrophonium', "So for our purpose on the exam, I'm not too worried about androfomia, right?", 'DL2-019 removed; edrophonium dropped from the DL2-011, DL2-015, DL2-021 and DL2-024 options.'),
 ('Alzheimer’s drugs', "For our exam purpose, I only need you to know rivastigamine and donepezil because those are your top more prescribed drugs for that purpose.", 'Galantamine removed from DL2-016 options and from DL2-017 and DL2-024 text; its half-life is not asked.'),
 ('Muscarinic agonists', "but for our purpose on the exam, I'm gonna expect you to know pilocarpine as one of the two, OK?", 'Cevimeline removed from DL2-027 options and teach text.'),
 ('Pilocarpine chemistry', "I don't care if you know that it is an aure, that is not hydrolyzed, that's mad Kim kind of stuff, right?", 'DL2-028 (hydrolysis by acetylcholinesterase) removed; hydrolysis distractor in DL2-029 replaced.'),
 ('Agonist efficacy', "But for exam purpose, we're gonna assume they all have equal efficacies, OK, and affinities", 'Carbachol versus pilocarpine in the heart is not asked.'),
 ('Overactive bladder', "So, those are gonna be the three that are gonna be responsible for me on the exam.", 'Oxybutynin, trospium and solifenacin only; DL2-044 rewritten without darifenacin and fesoterodine.'),
 ('Dose–response curves', "but on your exam too, there will not be any dose response curves, OK?", 'No DL2 item uses a curve.'),
 ('Question mix (10/7)', "So that will be about 20% of your questions on your exam will be about effects uh that your drugs will produce. Another 20% will be side effects and perhaps some drug-drug interactions. And then we're gonna have about 10% of those questions that, you know, uh, hopefully will challenge you a little bit more.", 'Recorded; DL2 items stay on mechanism, site, effects and adverse reactions.'),
 ('Mirtazapine agranulocytosis (10/7)', "Uh, and there is one rare side effect, uh, but we're not gonna worry too much about this. It's just FYI for us right now, OK?", 'Agranulocytosis not asked.'),
 ('SABA versus LABA (10/7)', "If you know that a terol is a beta2 agonist, that's good for me. It doesn't matter if it's short acting or long acting.", 'DL2-068 rewritten to identify the β2 agonists.'),
 ('β-blocker generations (10/7)', "Now, I don't want you to memorize which one is the 1st generation versus the 3rd generation. That's not the point over here.", 'Generations not asked; selectivity is (“that’s a must-know information for you”).'),
 ('Partial agonists (10/7)', "We're not gonna be talking about much about the partial agonists for this purpose because we already addressed that in the exam one, right?", 'Pindolol asked only as the partial agonist in the β-blocker group (DL2-071).'),
 ('Nitric oxide cascade (10/7)', "I'm never going to ask you to walk through every single one of these steps.", 'Nitric oxide items ask donor versus PDE block and cGMP, not the cascade steps.'),
]
REMOVED = {
 'DL2-019': 'edrophonium: “I’m not too worried about” it for the exam (diagnostic only)',
 'DL2-028': 'hydrolysis by acetylcholinesterase: pilocarpine’s chemistry is “FYI”, not tested',
}
for q in qs:
    if q['id'] in TQ:
        q['source'] = 'both'
        q['cite'] += '; transcript 10/5'
        q['quote'] = TQ[q['id']]
    if q['id'] in REMOVED:
        q['removed'] = REMOVED[q['id']]
ADR_ALL = {q['concept'] for q in qs if q['sub'] == 'adr'}
assert ADR_RELEASED <= ADR_ALL, ADR_RELEASED - ADR_ALL
HELD_CONCEPTS = ADR_ALL - ADR_RELEASED      # adrenergic concepts still held (ids kept)
for q in qs:
    if q['concept'] in TQ6 and q['sub'] == 'adr':
        sl, quote = TQ6[q['concept']]
        q['source'] = 'both'
        q['cite'] += f"; {ADR} slide{'s' if re.search('[–,]', sl) else ''} {sl}; transcript 10/6"
        q['quote'] = quote
        if q['concept'] in NOTE6:
            q['note'] = (q.get('note', '') + ' ' + NOTE6[q['concept']]).strip()
for q in qs:
    if q['concept'] in TQ7 and (q['sub'] == 'adr' or q['concept'] in NO_CONCEPTS):
        sl, quote = TQ7[q['concept']]
        q['source'] = 'both'
        q['cite'] += f"; {ADR} slide{'s' if re.search('[–,]', sl) else ''} {sl}; transcript 10/7"
        q['quote'] = quote
        if q['concept'] in NOTE7:
            q['note'] = (q.get('note', '') + ' ' + NOTE7[q['concept']]).strip()
assert set(TQ6) | (set(TQ7) - NO_CONCEPTS) == ADR_RELEASED, (set(TQ6) | set(TQ7)) ^ ADR_RELEASED
assert NO_RELEASED <= NO_CONCEPTS <= set(TQ7) and NO_CONCEPTS <= {q['concept'] for q in qs}
HELD_CONCEPTS |= NO_CONCEPTS - NO_RELEASED   # nitric-oxide items not yet taught (none after 10/7)
def is_held(q): return q['sub'] in HELD or q['concept'] in HELD_CONCEPTS

# --------------------------------------------------------------------------
# His tiers (student's report, 10/9 review), stored as `level`: 1 = predict a receptor's effect,
# 2 = two drugs together (good and bad interactions), 3 = reverse a drug's effect. Pure recall
# (class, MOA name, definition) gets no level. `ladder` joins the rungs of one ladder across files
# (see notes/BRIEF_EXAM2.md, Tiers and ladders). The existing `tier` field is not touched.
# --------------------------------------------------------------------------
LADDER_NAMES = {
    'atropine-poisoning': 'Atropine poisoning and physostigmine',
    'succinylcholine': 'Succinylcholine, halothane and dantrolene',
}
LEVELS = {
    'DL2-009': (2, 'succinylcholine'),
    'DL2-012': (1, None),
    'DL2-015': (3, 'atropine-poisoning'),
    'DL2-018': (3, None),
    'DL2-020': (1, None),
    'DL2-022': (1, None),
    'DL2-030': (1, None),
    'DL2-032': (1, 'atropine-poisoning'),
    'DL2-033': (1, None),
    'DL2-034': (3, None),
    'DL2-038': (1, None),
    'DL2-045': (1, None),
    'DL2-053': (2, None),
    'DL2-059': (1, None),
    'DL2-060': (1, None),
    'DL2-061': (1, None),
    'DL2-063': (3, None),
    'DL2-067': (1, None),
    'DL2-069': (1, None),
    'DL2-072': (1, None),
    'DL2-087': (1, None),
    'DL2-088': (1, None),
}
_ids = {q['id'] for q in qs}
assert set(LEVELS) <= _ids, set(LEVELS) - _ids
for q in qs:
    if q['id'] in LEVELS:
        q['level'], lad = LEVELS[q['id']]
        if lad:
            q['ladder'], q['ladderName'] = lad, LADDER_NAMES[lad]

# --------------------------------------------------------------------------
# Checks
# --------------------------------------------------------------------------
ABBR = {
 'NMJ': 'neuromuscular junction', 'AChE': 'acetylcholinesterase', 'BBB': 'blood', 'CNS': 'central nervous system',
 'HTN': 'hypertension', 'NE': 'norepinephrine', 'DA': 'dopamine', 'MAO': 'monoamine oxidase', 'PDE': 'phosphodiesterase',
 'cGMP': 'cyclic guanosine monophosphate', 'sGC': 'soluble guanylyl cyclase', 'NO': 'nitric oxide',
 'SAMA': 'short-acting muscarinic antagonist', 'LAMA': 'long-acting muscarinic antagonist', 'SABA': 'short-acting β2 agonist',
 'LABA': 'long-acting β2 agonist', 'PNS': 'parasympathetic', 'SNS': 'sympathetic', 'ACE': 'angiotensin-converting enzyme',
 'ARB': 'angiotensin II receptor blocker', 'ARBs': 'angiotensin II receptor blocker', 'MR': 'mineralocorticoid', 'RAAS': 'renin',
 'Nn': 'neuronal nicotinic', 'Nm': 'muscle nicotinic', 'GI': 'gastrointestinal',
}
fail = 0
for q in qs:
    opts = q['options']
    right = [o for o in opts if o['correct']]
    if q.get('multi'):
        if len(right) < 2 or len(right) == len(opts): print(q['id'], 'bad select-all'); fail += 1
    else:
        if len(right) != 1: print(q['id'], 'needs exactly one correct'); fail += 1
        L = max(len(o['t']) for o in opts)
        if len(right[0]['t']) == L and sum(1 for o in opts if len(o['t']) == L) == 1:
            print(q['id'], 'correct option is the longest'); fail += 1
    if len(set(o['t'] for o in opts)) != len(opts): print(q['id'], 'duplicate option'); fail += 1
    if not (3 <= len(opts) <= 7): print(q['id'], 'option count'); fail += 1
    if any(not o['why'] for o in opts): print(q['id'], 'missing why'); fail += 1
    blob = json.dumps(q, ensure_ascii=False)
    low = blob.lower()
    for ab, full in ABBR.items():
        if re.search(r'(?<![A-Za-z0-9-])' + re.escape(ab) + r'(?![A-Za-z0-9])', q['stem'] + ' '.join(o['t'] for o in opts) + ' ' + (q['teach'] if isinstance(q['teach'], str) else '')) and full.lower() not in low:
            print(q['id'], 'abbreviation not expanded:', ab)
    if '`' in blob or '${' in blob: print(q['id'], 'backtick'); fail += 1
if fail:
    raise SystemExit(f'{fail} problems')

# --------------------------------------------------------------------------
# Output: q_DL2.js
# --------------------------------------------------------------------------
here = os.path.dirname(os.path.abspath(__file__))
out = ["TOPICS.push({label:'Exam 2 drug list, checked against his lecture slides', id:'DL2', name:'Exam 2 drug list', prof:'Gottlieb', lecture:'DL2',",
       "  cite:'Pharmacology_Exam_2_Drug_List.pdf, checked against the ANS, NMJ, cholinergic and adrenergic decks',",
       "  subs:[" + ','.join(f"{{id:'{k}', name:'{n}', cite:'{c}'}}" for k, n, c in SUBS if k not in HELD) + "]});",
       '/* Generated by gen_druglist2.py from Pharmacology_Exam_2_Drug_List.pdf. Edit the generator, not this file. */',
       'QUESTIONS.push(']
# the nitric-oxide / cGMP items get their own sub
for q in qs:
    if q['concept'] in ('moa-nitrates', 'moa-pde', 'group-cgmp'):
        q['sub'] = 'no'
posted = [q for q in qs if not is_held(q) and not q.get('removed')]
out.append(',\n'.join(json.dumps(q, ensure_ascii=False) for q in posted))
out.append(');')
open(os.path.join(here, 'q_DL2.js'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')

# --------------------------------------------------------------------------
# Output: notes/DL2.md
# --------------------------------------------------------------------------
SEC = {'nmj': 'Neuromuscular', 'chol': 'Cholinergic', 'adr': 'Adrenergic (printed “ADNRENERGIC”)', 'raas': 'RAAS'}
def esc(s): return s.replace('|', '/')
md = ['# DL2 — Exam 2 drug list', '',
      'Source: `Pharmacology_Exam_2_Drug_List.pdf` (10 pages), the course’s official Exam 2 drug list (the PDF header credits Joshua Farias, Class of 2025). Columns: Drug / MOA / SOA / Side effects-ADRs / Extra-key information. Colour code: green = agonist, red = antagonist, blue = indirect antagonist, purple = donor. Where it disagrees with a slide, the question follows the slide and states the disagreement in a `note` (see Conflicts). Every section has now been taught and every item is posted. Adrenergic questions were posted drug by drug as he taught them: on 10/6 he taught the adrenergic deck through mirtazapine (slide 32), so the items on phenylephrine, cocaine, the amphetamines and methylphenidate, phenelzine, selegiline, prazosin and the -osins, clonidine and the α2 agonists, and mirtazapine’s mechanism were posted; on 10/7 he taught the rest of the deck (mirtazapine’s adverse reactions, phenoxybenzamine, the β agonists and β blockers, epinephrine, norepinephrine, cross-talk, nitric oxide and part of the lab tracings), so every adrenergic item is now posted. The three nitric oxide/PDE items are checked against slides 62–74 and the 10/7 audio and posted; the RAAS items are checked against the RAAS deck and the 10/8 audio and posted.',
      '',
      'Generated by `src/gen_druglist2.py` (writes `src/q_DL2.js` and this file). Parsing method: the text extraction (`decks/Pharmacology_Exam_2_Drug_List.txt`) was read alongside page renders of the PDF to assign each cell to its column; rows that run across a page break are given both pages.',
      '',
      'Verification decks: `Autonomic Nervous System.pdf`, `PCOL-NMJ_PCOL_2026s_pptx.pdf`, `PCOL-Cholinergic-26s.pdf`, `PCOL-Adrenergic_PCOL-26s_PTII_pptx.pdf` (slides 1–32 taught 10/6, slides 33–85 taught 10/7; text from the student’s annotated copy, re-read 10/8), `PCOL-RAAS_26s.pdf` (taught 10/8). Day 1 slide 8 (Exam 1 deck) says Exam 2 tests MOA, SOA, ADRs and DDIs and not use/indication, dose, route or brand names, so the bank asks few use items and no brand names. On 10/5 he repeated it: “you don’t need to know brand names for the exam, just generic” (see Exam scope below).',
      '']
for sec in ['nmj', 'chol', 'adr', 'raas']:
    md += [f'## {SEC[sec]}', '', '| Drug(s) | Colour | MOA | SOA | ADRs | Key information | Page | Verified |', '|---|---|---|---|---|---|---|---|']
    for r in ROWS:
        if r['sec'] != sec: continue
        ver = ('slide: ' + r['slides']) if r['status'] == 'slide' else 'list only'
        md.append(f"| {esc(', '.join(r['drugs']))} | {r['colour']} | {esc(r['moa'])} | {esc(r['soa'])} | {esc(r['adr'])} | {esc(r['key'])} | {r['page']} | {esc(ver)} |")
    md.append('')
ver_drugs = [d for r in ROWS if r['status'] == 'slide' for d in r['drugs']]
unv_drugs = [d for r in ROWS if r['status'] == 'list' for d in r['drugs']]
md += ['## Verification status', '',
       f'Confirmed on a slide ({len(ver_drugs)} entries): ' + '; '.join(ver_drugs) + '.', '',
       f'List only, no slide yet ({len(unv_drugs)} entries): ' + '; '.join(unv_drugs) + '.', '',
       '## Conflicts / uncertain (list vs slide vs transcript)', '',
       'The slide wins over the list; where the transcript (10/5, 10/6, 10/7 or 10/8) is explicit, his words win over both.', '',
       '| Drug | Drug list says | Slide says | Transcript says | Resolution |', '|---|---|---|---|---|']
for d, a, b, t, c in CONFLICTS:
    md.append(f'| {esc(d)} | {esc(a)} | {esc(b)} | {esc(t)} | {esc(c)} |')
md += ['', '## Exam scope from transcripts 10/5 and 10/7', '',
       'His statements on 10/5 and 10/7 about what Exam 2 asks, and what the bank does about each. Removed items keep their ids in the generator so later ids do not shift; they are not posted.', '',
       '| Topic | His words (10/5 unless marked) | Effect on the bank |', '|---|---|---|']
for k, w, e in SCOPE:
    md.append(f'| {esc(k)} | “{esc(w)}” | {esc(e)} |')
md += ['', 'Removed: ' + '; '.join(f'{i} ({r})' for i, r in REMOVED.items()) + '.', '',
       f"Transcript 10/5 (`transcripts/2026-10-05_transcript.txt`) covers the rest of the NMJ deck and the whole cholinergic deck; {sum(1 for q in qs if q['id'] in TQ and not q.get('removed'))} posted items carry his words as their quote (source `both`).", '',
       f"Transcript 10/6 (`transcripts/2026-10-06_transcript.txt`) covers the adrenergic deck from slide 1 through mirtazapine (slide 32); {len(TQ6)} adrenergic items were released with his words as their quote.", '',
       f"Transcript 10/7 (`transcripts/2026-10-07_transcript.txt`) covers the rest of the adrenergic deck (slides 33–85: mirtazapine’s adverse reactions, phenoxybenzamine, β receptors and agonists, epinephrine and epinephrine reversal, norepinephrine, β blockers, cross-talk, nitric oxide, lab tracings); {len(set(TQ7) - NO_CONCEPTS)} more adrenergic items are released with his words as their quote, cite the deck slides and '; transcript 10/7': " + ', '.join(q['id'] + ' (' + q['concept'] + ')' for q in qs if q['concept'] in TQ7 and q['concept'] not in NO_CONCEPTS) + f". The nitric oxide/PDE items ({', '.join(q['id'] for q in qs if q['concept'] in NO_CONCEPTS)}) are checked and quoted the same way and released by concept (NO_RELEASED); they are posted. Adrenergic or nitric oxide items still held: " + (', '.join(q['id'] + ' (' + q['concept'] + ')' for q in qs if q['concept'] in HELD_CONCEPTS) or 'none') + '.', '']
md += [f"Transcript 10/8 (`transcripts/2026-10-08_transcript.txt`) covers the whole RAAS deck (`{RAAS}`, slides 1–30, then Jeopardy). All {sum(1 for q in qs if q['sub'] == 'raas')} RAAS items were checked against the slides and the audio: each quotes him, cites list page, deck slides and transcript 10/8, and has source `both`; none was removed (every drug in the section was taught). Conflicts with the list are in the table above.", '']
md += ['', '## Review 10/10', '',
       'Every posted item was re-checked against the list, the slides and the 10/5–10/8 transcripts. No key changed: each key still matches his slides and words, with the list-vs-lecture conflicts in the table above.', '',
       '- Stems put in his formats (“X is most likely to cause …”, “Which of the following describes the site of action of …”, “least likely effect”), and no stem refers to the list any more (“Which … are listed”): DL2-003, DL2-004, DL2-007, DL2-020, DL2-022, DL2-025, DL2-030, DL2-032, DL2-050, DL2-057, DL2-063, DL2-064, DL2-067, DL2-069, DL2-072.',
       '- Every option’s `why` now says by mechanism why it is right or wrong (bare “Listed.” or “That is X.” explanations rewritten); DL2-059 (now explains the α2 brake on the parasympathetic nerve) and DL2-076 teach text corrected (DL2-076 had called the low-versus-high-dose switch “epinephrine reversal”; reversal is the high dose after an α1 blocker), DL2-055 and DL2-079 teach text completed, DL2-078 no longer names hyperglycemia (list only).',
       '- Explain-more links: app.js links Exam 2 questions by keyword on concept, sub and tags, with the sub as fallback (adr → the α guide). Concepts renamed so each item reaches the section that teaches it: DL2-018 reverse-curare-neostigmine and DL2-024 group-indirect-ache (cholinesterase inhibitors, guide 3, not the NMJ guide), DL2-055 group-indirect-reuptake-release (indirect adrenergic drugs, guide 5, not α), DL2-072 group-asthma-beta-blockers and DL2-075 oab-tell-mirabegron (β drugs, guide 7, not α). Checked with linksFor in the built page.',
       '']
md += ['', '## Review 10/11 (independent content audit)', '',
       '- DL2-040 (tiotropium spares the heart): the distractor “It does not bind M2 receptors” was defensible from slide 28 (M1 and M3) and the list (“does not target M2”); replaced by “It blocks nicotinic, not muscarinic, receptors”. Key unchanged: “It stays mainly in the lungs” (10/5 “they don’t get systemic”).',
       '- DL2-032 (atropine overdose): keyed “Sedation” until 10/11; now keys the slide-32 overdose effects (“Hallucinations and restlessness”, dose-dependent). Convention: sedation at anti-DUMBBELSS doses (10/5 “you’re gonna go sedated”), hallucinations, restlessness and coma at overdose (slide 32). L09-040 and L09-027 carry the same note.',
       '- Explanations by mechanism: DL2-009 (Ca++ release from skeletal muscle with halothane), DL2-073 (which receptors labetalol binds and what follows), DL2-036 (drowsiness via central M1/H1 block), DL2-015 (why echothiophate cannot be the antidote: irreversible organophosphate, eye drops only), and the remaining “Listed …” / “That is X” whys in DL2-004, -007, -017, -022, -046, -047, -050, -070, -076, -077.',
       '- Stems put in his forms: DL2-038, DL2-059, DL2-061, DL2-083, DL2-088 (“X is most likely to cause … by:”, “… comes from:”).',
       '']
md += ['', '## Questions', '']
per = {}
for q in qs: per[q['sub']] = per.get(q['sub'], 0) + 1
md.append(f"{len(qs)} questions written, {len(posted)} posted, {len(REMOVED)} removed by his exam-scope statements (all skill `drug`; {sum(1 for q in qs if q.get('multi'))} select-all). Per sub: " + ', '.join(f'{k} {v}' for k, v in per.items()) + '.')
md.append('')
for q in qs:
    md.append(f"- {q['id']} ({q['sub']}{', HELD' if is_held(q) else ''}{', REMOVED' if q.get('removed') else ''}{', select-all' if q.get('multi') else ''}{', note' if q.get('note') else ''}{', transcript 10/6' if q['concept'] in TQ6 and q['sub'] == 'adr' else (', transcript 10/7' if q['concept'] in TQ7 and (q['sub'] == 'adr' or q['concept'] in NO_CONCEPTS) else (', transcript 10/8' if q['sub'] == 'raas' else (', transcript 10/5' if q['source'] == 'both' else '')))}): {q['stem']}")
open(os.path.join(here, '..', 'notes', 'DL2.md'), 'w', encoding='utf-8').write('\n'.join(md) + '\n')
print(len(posted), 'drug-list questions posted,', len(REMOVED), 'removed,', len(qs) - len(posted) - len(REMOVED), 'held until their slides and transcripts arrive;', 'per sub', per)
print('adrenergic released:', ', '.join(q['id'] for q in qs if q['sub'] == 'adr' and not is_held(q)))
