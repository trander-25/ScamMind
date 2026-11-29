# Related work và reusable research directions

17references thực sự được cite trong P1 đã lưu metadata từ officialsource tại
[cited_references.bib](../references/cited_references.bib). Chỉ metadata, không copy implementation.
Đọc title/abstract/source khi có quyền truy cập; chưa tái hiện các nghiên cứu tham chiếu.

| P1 ref | Nguồn / khoa học liên quan | Reuse và tình trạng tài nguyên |
| --- | --- | --- |
| [6] Pickering & Garrod2006, Research on Language and Computation4:203–228 | [DOI](https://doi.org/10.1007/s11168-006-9004-0): phân biệt linguistic alignment và situation model | Cơ sở multi-levelrepresentation, không fraud labels; fulltextlicense chưa xác minh nên index-only |
| [7] Pickering & Garrod2004, BBS27:169–190 | [publisher](https://doi.org/10.1017/S0140525X04000056), [institutionalPDF](https://www.pure.ed.ac.uk/ws/files/11823730/Toward_a_mechanistic_psychology_of_dialogue.pdf): IAM/automatic coordination | Theoreticalmodel không pretrained encoder; accessible PDF có commentaries/response ngoài targetarticle; không có original alignment implementation từ paper2026 |
| [11] Schober & Clark1989, CognitivePsychology21:211–232 | Understanding by addressees and overhearers | Common-ground/participation khác đơn thuần surfaceoverlap; metadata P1, associatedcode chưa assessed |
| [12] Branigan/Pickering/Cleland2000, Cognition75:B13–B25 | [DOI](https://doi.org/10.1016/S0010-0277(99)00081-5): confederate-scripting experiment về syntactic priming | Giải thích vì sao cú pháp có thể co-ordinate; không chứng minh relation-label Jaccard là validintentmeasure; rawmaterials chưa tìm thấy |
| [13] Garrod & Pickering2009, Topics in CognitiveScience1:292–304 | [publisher](https://doi.org/10.1111/j.1756-8765.2009.01020.x): dialogue như joint action và phối hợp nhiều mức | Tách sharedunderstanding khỏi motor/lexical imitation; không code/schema dùng trực tiếp |
| [15] Danescu-Niculescu-Mizil/Gamon/Dumais2011, WWW:745–754 | [authorPDF](https://www.cs.cornell.edu/~cristian/papers/accommodation.pdf), arXiv1105.0673: linguistic style accommodation trong Twitterconversations | Related ConvoKit [Coordination](https://convokit.cornell.edu/documentation/coordination.html) có style markers; không thay thế contentwordJaccard hoặc exact2026code |
| [16] Clark1996, Using Language, Cambridge | Grounding và jointmeaning, P1bibliography | Design evidence giúp người dùng kiểm tra shared purpose; copyrightedbook index-only |
| [3] Sunshine etal2009, USENIXSecurity:399–416 | [USENIX](https://www.usenix.org/conference/usenixsecurity09/technical-sessions/presentation/crying-wolf-empirical-study-ssl-warning): warning effectiveness | Userbehavior evaluation quan trọng hơn modelaccuracy; không assume transfer từSSL sang scam chat |
| [4] Akhawe/Felt2013, USENIXSecurity:257–272 | [USENIX](https://www.usenix.org/conference/usenixsecurity13/technical-sessions/presentation/akhawe): largefieldstudy browserwarnings | Ecologicalvalidation/fatigue cues; rawlogs/privacy không thu trong task |
| [8] Tamal etal2024, FrontiersComputerScience6:1428013 | featurevectorization+supervisedphishing; P1II.A/p6 | Snapshotbaseline có thể comparison sau này, không implicitdependency |
| [9] Buono/Desolda/Greco/Piccinno2023, CHIEA | [DOI](https://doi.org/10.1145/3544549.3585802), interrupt+explain emailwarnings | HCI interventiondesign; exactUIcode chưa tìm thấy, không tạo lại tất cả |
| [10] Desolda etal2023, IJHCS176:103056 | [institutionalpostprint](https://ricerca.uniba.it/bitstream/11586/431407/7/IJHCS%2023%20-%20Manuscript%20final%20-%20post%20print.pdf): explanations of suspiciousfeatures | Evidence-to-explanation architecture candidate; staticwebsitecues khác longitudinalalignment |
| [14] Faber2024 LoveFraud02 | Mendeleyprimaryversion1, CC BY4 | Raw83 files acquired/hash verified; original 47manualannotations absent |
| [1],[2],[5],[17] | Andersonetal2013 cybercrimecost; Oak/ShafiqSOUPS2025 scamReddit; Dasetal2019 phishingSoK; Li/KeungetalCOMPSAC2024 classdiagramCoT | Context/caveats và LLMstructuredexplanationfuturework, không actualLLMmethod của alignmentpaper |

## Related datasets — độc lập original cohort

| Dataset | Quy mô/language/format/annotations | Rights/privacy/recommendeduse |
| --- | --- | --- |
| [DailyDialog](https://aclanthology.org/I17-1099/) và [datasetcard](https://huggingface.co/datasets/li2017dailydialog/daily_dialog) | 13,118human-writtenEnglishdialogues; turns/emotion/dialogueact labels | CardCC BY-NC-SA4; sourceeducationaldialoguekhác romancechats; index-only, chưa download; needlength/topicmatchedcontrols không original10benign |
| [EmpatheticDialogues](https://github.com/facebookresearch/EmpatheticDialogues) | ~25kEnglishconversations grounded in emotion; officialCSVarchive | repoLICENSE phải review trước acquire/reuse, emotionalpersonalcontext potentiallysensitive; index-only; useful trust/empatheticbenign specificity nhưng chưa goldscamnegative |
| [CornellMovie-Dialogs](https://www.cs.cornell.edu/~cristian/Cornell_Movie-Dialogs_Corpus.html) | 304,713 utterances/220,579exchanges,617movies; fictionalEnglishscripts; character/movie metadata | originalfilmrights/license notfullyverified; index-only; stylecoordination stresscontrol, không genuineorganicvictimconversation |
| PreScam/PsyScam | Existing ignored `data/raw/prescam`/`data/raw/scriptmind`; PreScamdemo100, supplement12237, PsyScam730 | Không redownload. Defensive/research rights theo manifest của module; generatedscamprogression không originalLoveFraudcontrol; exactcohort/splits unresolved |
| VietnameseSMS | Existing2991 records theo PreScamresourceinventory; Vietnamese text/labels | CC BY4 theo sourceREADME trong module; không bilateralconversation, chỉ adjacentVietnamesecontextresource; không đủ alignmentvalidation |

Additionaldatasets chưa được dùng để tạo original 20 stimuli. Benign goldlabel cần audit nội dung,
source và consent; không lấy absence of scamlabel làm bằng chứng non-scam. Topic/length mismatches
có thể làm semanticdivergence trông predictive giả. Futurestudy nên match genre và conversation length,
include legitimatefinancial requests, measurefalsepositives và Full/Partialcontexts riêng.
