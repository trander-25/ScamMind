# Implementation decisions và provenance

| Decision | Provenance / lý do / ảnh hưởng |
| --- | --- |
| Dedicateduvmember, sharedConversationadapter | EXTENSION: giữ nghiên cứu riêng, không duplicateprovider, không paper-to-paper imports |
| Preserve arXivv1profile | EXPLICIT source full6pages; author lab PDF identicalbytes; Crossrefpublishedmetadata riêng |
| Manualmapping/annotationrequired | EXPLICIT firstrequestmanual; EXTENSION source SHA/pseudonymous reviewer/status schema để tránh staleannotations |
| Cutrawbeforemerge | EXTENSION resolving P1IV.Aambiguity; ngăn same-speakerrequest contamination |
| Defaultrejectunpairededges; opt-in drop | EXTENSION: rawprefix có thể kết thúcA trướcrequestB; phải chọn rõ bỏ leadingB/trailingA để giữ completepairs; không silentlyreanchor |
| Physical-lineIDs/source IDs | EXTENSION: evidence/traces giữ source order; splitlines không parsefakeclock |
| UTF8-sig78/cp1252candidate5 | Localstructuralinspection, không authorparameter; encodingexplicit từngfile, strictdecode |
| Regex+configstopwords | EXTENSION linkedUNDISCLOSED actualtokenizer/stoplist; không claim regexequalslinguisticcontentwords |
| Numericundefined=null | EXTENSION linkedUNDISCLOSED empty/zeropolicy; không ép0/1; rejectnonfinite/dimensions |
| EMAformulaunchanged | EXPLICIT P1III; first cosine invariance noted, no hiddenwarmup/renorm |
| Localoptionalmodeladapters | EXTENSION: existingdirectories/local_files_only/no remote code; originalIDs unknown; runtimenotverified |
| Hash-bound suppliedfeatures | EXTENSION: reproducibleofflinefixtures/externalfeatures; IDs/hashes logged, synthetic clearlylabelled |
| Recent5trailingtrend | UIrecent5 EXPLICIT, slope/tolerancepattern EXTENSION; thresholds configurable, không validated |
| Hint2/3onlyvisiblelevels | EXPLICIT ablationgating; không fullpatterntext fromhiddenlevels để tránh confound |
| Student-t95CI/average-tiedSpearman/wilcoxauto | EXTENSION choices where originaldetails unavailable; per-conversationunit preserved |
| Humanmeans pertrial→participant/Holm | EXTENSION: documentcensoring/multiplicity; original aggregation/correctionundisclosed |
| Nooriginal UI/LLM | UNDISCLOSED UIcode; P1V futureLLM only; currentdeterministictextEXTENSION |

No commit/push, no rawconversationtext in Git/logs/API, no changes to existingresearchimplementations.
RootADR0008 records workspace/dependency/statusdecision. Reusablecapabilities promotion proposedonly.
