# papers

- **Mục đích:** Vị trí các paper packages độc lập trong tương lai.
- **Phạm vi:** Có [CASE offline package](01_case/README.md); [SCRIPTMIND offline](scriptmind/README.md) cũng có code; catalog ở ../registry.yaml.
  [PreScam defensive offline](prescam/README.md) thêm code với gaps được ghi rõ;
  APP chỉ có domain knowledge docs, multi-level-alignment chưa triển khai.
- **Được đặt:** Mỗi paper một ID ổn định và package tự chứa theo template.
- **Không đặt:** Module dùng chung của nhiều paper hoặc product implementation.
- **Phụ thuộc:** Mỗi paper chỉ dùng code của chính nó và neutral infrastructure; không phụ thuộc chéo.
- **Mở rộng:** Tạo paper khi task bắt đầu, ghi metadata/resources/spec trước code và đăng ký path thật.

