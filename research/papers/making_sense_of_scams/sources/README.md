# Local original artifacts

`local/` ignored chứa conference.pdf (byte-identical suppliedv1), arxiv-source.bin (tar archive),
crossref.json và mendeley-page-metadata.json. Originalbytes/hash ở resources/manifest.json.
Không execute script/TeX upstream, không redistribute toàn văn khi chưa có license rõ.

Thu lại bằng `curl --fail --location` từ confirmedURLs trong manifest; sau đó so SHA256.
SourcearXiv archive URL https://arxiv.org/src/2604.23973v1. Publisherauthorlab PDF URL
https://asi.cs.cityu.edu.hk/paper/COMPSAC_COMPSAC69091.2026.00163.pdf.
Không cần tải lại để chạy demo/tests. Original dataset nằm rootdata/raw, không duplicate ở đây.
