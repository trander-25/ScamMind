# Discrepancies và quyết định kỹ thuật

| ID | Bằng chứng | Rủi ro | Local decision / provenance |
| --- | --- | --- | --- |
| D01 |PaperTable8 scam/non_scam vs sourcevishing/non_vishing |Sai nhãn/F1 |Explicit aliases, raw unchanged / ADAPTER |
| D02 |README keyed dict vs dataset.py DataFrame(data) |Potential orientation bug |Support keyed/list;actual CSIDunverified / REPRODUCTION |
| D03 |Paper5epochs/PagedAdamW vs README3/adamw_torch |Không thể dùngexample làmrun manifest |Separate configs, null missing actual values / UNVERIFIED |
| D04 |Paperattention+FF vs trainerq/k/v/o |Khác phạm vi LoRA |No invented feed-forward module names / UNDISCLOSED |
| D05 |FP/FN Table 2 no clear denominator/code |Classconditional≠count/N |Report both, not assertoriginal / REPRODUCTION |
| D06 |Raw CSV dropsconv_id;refiner loosefallback |Misalignment/guessed classification |RequireIDs;strict parse invalid / ADAPTER |
| D07 |Table 6/E5/Table 9 numbering/coupleduplicates |Wrongtransitionmerges |VersionE5;archiveTable9verbatimnumerics / ORIGINAL_PAPER anomaly |
| D08 |Eq1 no E/SD estimator |Pearsonprofile not exactpaper |CallerSD + namedassumption report / INFERRED |
| D09 |98recruited vsmain90+prelim8 |WrongN/tests |Separatecohorts30/group / EXPLICIT ETable13 |
| D10 |Figure 10 bars vsTable21means;highestfinalprose vsTable23 stage4 higher |Overstatecognitiveimpact |Numerictableauthority;no graphdigitization / REPRODUCTION |
| D11 |Overall~13% vs ACC.98−.90=.08 |Inventpercentagepoints |Archiveclaim, no aggregateformula / UNVERIFIED |
| D12 |Table 10 “Clade-10B-Instruct” |Modelreplacementbyguess |Retain anomaly, no availabilityclaim / UNVERIFIED |
| D13 |Table 7benignrationale vsTable8benignlabel only |RejectvalidGT oracceptinvalidprediction |SeparateGroundTruth/Prediction / EXPLICIT |
| D14 |PublicFII listtargets vs aligned SBS |Inventalignment |Relatedsampleloader, separateannotationinput / REPRODUCTION |
| D15 |Table 20 signs appear inconsistentwith stage averages |Wrongdirectionpairwise claim |Preservepublishedsigns, flagnotrecalculated / ORIGINAL_PAPER anomaly |

Local docs không lấy supplemental Markdown làm bằng chứng mạnh hơn finalPDF. Không có thay
model âm thầm hoặc patch original dataset. No scientific output generated to resolve contradictions.
