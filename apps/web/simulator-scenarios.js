// Synthetic input fixtures. Analysis and recommendations always come from the API.
window.ScamMindScenarios = [
  {
    id: 'cold', name: ['Kẻ lừa đảo chưa được biết đến', 'Cold-start scam'],
    description: ['Người mới nhận việc chuẩn bị đóng phí cho một người nhận mới.', 'A new recruit is preparing to pay a fee to a new recipient.'],
    role: ['Bạn là người đang tìm việc. Người liên hệ yêu cầu một khoản phí nhận việc.', 'You are a job seeker asked to pay an onboarding fee.'],
    known: ['Số tiền và người nhận mới, chưa có cảnh báo trong ví demo.', 'Amount and new recipient, no warning in the demo wallet.'],
    observe: ['Quan sát AI hỏi mục đích trước khi có thông tin về việc tuyển dụng.', 'Observe how AI asks for purpose before learning about the job offer.'],
    initialContext: 'LIMITED_CONTEXT', trigger: 'preventive', amount: 3000000,
    recipient: 'MINH AN · DEMO', purpose: '', recipient_status: 'unknown',
    conversation: '',
    answers: [['Tôi đóng phí để nhận việc làm từ xa. Họ yêu cầu chuyển trong 10 phút và giữ bí mật.', 'I am paying for a remote job. They ask me to transfer within ten minutes and keep it secret.']],
    evidence: ['Nhà tuyển dụng: Chuyển phí giữ chỗ trong 10 phút vào tài khoản cá nhân. Đừng trao đổi với ai, sau khi đóng phí mới gửi hợp đồng.', 'Recruiter: Transfer the reservation fee to my personal account within ten minutes. Keep it secret. The contract comes after payment.']
  },
  {
    id: 'partial', name: ['Chỉ có một phần hội thoại', 'Partial conversation'],
    description: ['Có yêu cầu chuyển tiền nhưng danh tính và mục đích còn thiếu.', 'A payment request with missing identity and purpose.'],
    role: ['Bạn nhận một yêu cầu chuyển khoản kèm vài dòng tin nhắn.', 'You received a transfer request and a short message.'],
    known: ['Giao dịch và một đoạn hội thoại được bạn cho phép chia sẻ.', 'Transaction and a conversation excerpt you choose to share.'],
    observe: ['Quan sát câu hỏi bổ sung bám vào dữ liệu đã biết.', 'Observe questions that build on known information.'],
    initialContext: 'PARTIAL_CONTEXT', trigger: 'user_triggered', amount: 2500000,
    recipient: 'THANH HA · DEMO', purpose: '',
    conversation: ['Bạn chuyển khoản trước rồi tôi gửi giấy tờ sau.', 'Transfer the money first and I will send the paperwork later.'],
    answers: [['Người này nói là đại diện công ty, nhưng tôi chưa xác minh danh tính.', 'They claim to represent a company, but I have not verified their identity.']],
    evidence: ['Tôi chưa có hợp đồng và chỉ liên hệ người này qua tin nhắn.', 'I do not have a contract and have only contacted them by message.']
  },
  {
    id: 'full', name: ['Có đầy đủ hội thoại', 'Full conversation'],
    description: ['Mục đích, người yêu cầu và hoàn cảnh được trình bày rõ.', 'Purpose, requester and circumstances are available.'],
    role: ['Bạn đang cân nhắc đóng phí nhận việc qua tin nhắn.', 'You are considering paying a recruitment fee requested by message.'],
    known: ['Mục đích và hội thoại khi bạn cho phép sử dụng.', 'Purpose and conversation after you approve sharing.'],
    observe: ['Quan sát evidence links và hướng dẫn xác minh từ nội dung thực.', 'Observe evidence links and guidance grounded in the submitted text.'],
    initialContext: 'FULL_CONTEXT', trigger: 'user_triggered', amount: 3000000,
    recipient: 'MINH AN · DEMO', purpose: ['Đóng phí nhận việc', 'Recruitment fee'],
    conversation: ['Tôi đang tìm việc tại nhà. Một người tự xưng là nhà tuyển dụng liên hệ qua ứng dụng nhắn tin, yêu cầu chuyển 3 triệu vào tài khoản cá nhân trong 10 phút để giữ chỗ. Họ không cung cấp tên pháp nhân, chỉ gửi hợp đồng sau khi tôi đóng phí và dặn không hỏi người khác.', 'I am seeking remote work. Someone claiming to be a recruiter contacted me by chat and requested three million VND to a personal account within ten minutes. They will only provide a contract after payment, give no legal company name, and ask me to keep it secret.'],
    answers: [], evidence: ''
  },
  {
    id: 'risk', name: ['Giao dịch bất thường', 'Risk-triggered transaction'],
    description: ['Ví demo phát hiện tín hiệu hành vi cần kiểm tra thêm.', 'The demo wallet has a behavioral signal to investigate.'],
    role: ['Bạn thực hiện giao dịch khác thói quen thường ngày.', 'You are making a transfer outside your usual pattern.'],
    known: ['Tín hiệu bất thường và cảnh báo bắt buộc từ ví demo.', 'Behavioral anomaly and a mandatory demo-wallet warning.'],
    observe: ['Quan sát ngữ cảnh bên ngoài bổ sung cho cảnh báo của đối tác.', 'Observe how external context complements the partner warning.'],
    initialContext: 'LIMITED_CONTEXT', trigger: 'risk_triggered', amount: 15000000,
    recipient: 'QUOC BAO · DEMO', purpose: '', behavioral_anomaly: true, mandatory_warning: true,
    conversation: '', answers: [['Có người tự xưng cán bộ yêu cầu tôi chuyển để xác minh tài khoản.', 'Someone claiming to be an official asked me to transfer money to verify my account.']],
    evidence: ['Họ gọi điện và yêu cầu chuyển ngay, không cho tôi hỏi người thân.', 'They called and demanded immediate payment, telling me not to consult relatives.']
  },
  {
    id: 'legitimate', name: ['Giao dịch hợp lệ', 'Legitimate transaction'],
    description: ['Thanh toán hàng đã nhận, có hóa đơn và đối chiếu người bán.', 'Paying for delivered goods with an invoice and verified seller.'],
    role: ['Bạn mua bàn tại cửa hàng quen và đã nhận hàng.', 'You bought and received a table from a familiar store.'],
    known: ['Mục đích, hóa đơn đối chiếu và hoàn cảnh giao dịch.', 'Purpose, checked invoice and payment circumstances.'],
    observe: ['Quan sát cách AI xem xét giải thích hợp lý và giới hạn đánh giá.', 'Observe consideration of benign explanations and assessment limits.'],
    initialContext: 'FULL_CONTEXT', trigger: 'preventive', amount: 1800000,
    recipient: 'CUA HANG AN NHIEN · DEMO', purpose: ['Thanh toán bàn đã nhận', 'Payment for a delivered table'],
    recipient_status: 'known', new_recipient: false,
    conversation: ['Tôi đang ở cửa hàng quen, đã nhận bàn, kiểm tra hàng và hóa đơn. Chủ cửa hàng yêu cầu thanh toán 1,8 triệu vào tên tài khoản đúng trên hóa đơn. Tôi đã đối chiếu trực tiếp tại quầy và không bị thúc ép.', 'I am at a familiar store and have received and checked a table and its invoice. The owner requests 1.8 million VND to the account named on the invoice. I verified this at the counter without pressure.'],
    answers: [], evidence: ''
  },
  {
    id: 'insufficient', name: ['Người dùng không muốn chia sẻ', 'Insufficient evidence'],
    description: ['Người chuyển tiền chọn kết thúc khi còn thiếu ngữ cảnh.', 'The payer ends the check with limited context.'],
    role: ['Bạn muốn kiểm tra nhưng muốn giữ riêng mục đích giao dịch.', 'You want a check while keeping the payment purpose private.'],
    known: ['Số tiền và thông tin người nhận trong ví demo.', 'Amount and demo recipient information.'],
    observe: ['Chọn từ chối chia sẻ và quan sát cách phiên kết thúc.', 'Decline sharing and observe how the session ends.'],
    initialContext: 'LIMITED_CONTEXT', trigger: 'user_triggered', amount: 2000000,
    recipient: 'THANH HA · DEMO', purpose: '', conversation: '', answers: [], evidence: ''
  },
  {
    id: 'custom', name: ['Tùy chỉnh kịch bản', 'Custom scenario'],
    description: ['Chỉnh giao dịch và dữ liệu đầu vào theo tình huống của bạn.', 'Configure transaction and inputs for your own scenario.'],
    role: ['Bạn tự quyết định hoàn cảnh và nội dung được chia sẻ.', 'Choose the circumstances and information to share.'],
    known: ['Chỉ các dữ liệu bạn nhập và cho phép sử dụng.', 'Only information you enter and approve.'],
    observe: ['Mở Cấu hình để chọn trigger và tín hiệu ví demo.', 'Open Settings to choose triggers and demo-wallet signals.'],
    initialContext: 'LIMITED_CONTEXT', trigger: 'user_triggered', amount: 1000000,
    recipient: 'NGUOI NHAN · DEMO', purpose: '', conversation: '', answers: [], evidence: ''
  }
];
