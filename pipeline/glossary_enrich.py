# 用語ページの追加情報（2026-12-28）
# ・content/laws.json        ：用語ページの「根拠の法令と条文」に使う法令（法令DBの確定データの写し）
# ・content/obligations.json ：「この言葉が関係する手続きと期限」に使う義務（法令DB「義務・期限一覧」の確定分だけ）
# ・content/glossary/*.json  ：law_refs / history / procedures / tools / jp_diff_ja / misconceptions を足す
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]

LAWS = {  # id: (名前ja, 名前vi, 番号, 最終確認日, 出典URL)
 "L-001": ("最低賃金の政令（2027年〜）", "Nghị định về lương tối thiểu (từ 2027)", "399/2026/NĐ-CP", "2026-12-28",
           "https://bcp.cdnchinhphu.vn/334894974524682240/2026/11/3/399-2026-nd-cp-02112026-7-signed-1793684530261604549754.pdf"),
 "L-002": ("最低賃金の政令（2026年）", "Nghị định về lương tối thiểu (năm 2026)", "293/2025/NĐ-CP", "2026-12-15",
           "https://helpact.misa.vn/kb/cap-nhat-muc-luong-toi-thieu-vung-tu-1-1-2026/"),
 "L-003": ("雇用法2025", "Luật Việc làm 2025", "74/2025/QH15", "2026-12-15",
           "https://thuvienphapluat.vn/van-ban/lao-dong-tien-luong/luat-viec-lam-2025-so-74-2025-qh15-530912.aspx"),
 "L-005": ("外国人労働者の政令", "Nghị định về người lao động nước ngoài", "219/2025/NĐ-CP", "2026-12-15",
           "https://kpmg.com/vn/vi/home/phan-tich-chuyen-sau/2025/08/decree-219-regulating-foreign-workers-working-in-vietnam.html"),
 "L-006": ("社会保険法2024", "Luật Bảo hiểm xã hội 2024", "41/2024/QH15", "2026-12-28",
           "https://thuvienphapluat.vn/van-ban/Bao-hiem/Luat-Bao-hiem-xa-hoi-557190.aspx"),
 "L-007": ("強制社会保険の細則", "Nghị định hướng dẫn BHXH bắt buộc", "158/2025/NĐ-CP", "2026-12-15",
           "https://www.vcci.com.vn/tin-tuc/nghi-dinh-158-2025-nd-cp-quy-dinh-moi-ve-bao-hiem-xa-hoi-bat-buoc"),
 "L-008": ("労働・社会保険分野の罰則", "Nghị định xử phạt lĩnh vực lao động, BHXH", "283/2026/NĐ-CP", "2026-12-15",
           "https://www.crowe.com/vn/news/decree-283-2026-on-administrative-penalties-in-the-fields-of-labour-and-si"),
 "L-009": ("個人所得税法2025", "Luật Thuế thu nhập cá nhân 2025", "109/2025/QH15", "2026-12-15",
           "https://tapchicongthuong.vn/nhung-diem-moi-cua-luat-thue-thu-nhap-ca-nhan-nam-2025-va-tac-dong-den-doi-song-kinh-te-xa-hoi-556804.htm"),
 "L-010": ("労働組合法2024", "Luật Công đoàn 2024", "50/2024/QH15", "2026-12-15",
           "https://thuvienphapluat.vn/van-ban/Doanh-nghiep/Luat-Cong-doan-445264.aspx"),
 "L-011": ("労働組合費の細則", "Nghị định về kinh phí công đoàn", "105/2026/NĐ-CP", "2026-12-15",
           "https://thuvienphapluat.vn/lao-dong-tien-luong/chi-tiet-7-thay-doi-ve-dong-kinh-phi-cong-doan-tu-1652026-ra-sao-60112.html"),
 "L-012": ("個人データ保護法", "Luật Bảo vệ dữ liệu cá nhân", "91/2025/QH15", "2026-12-15",
           "https://luatvietnam.vn/tin-van-ban-moi/da-co-luat-bao-ve-du-lieu-ca-nhan-2025-so-91-2025-qh15-186-102925-article.html"),
 "L-013": ("個人データ保護法の細則", "Nghị định hướng dẫn Luật Bảo vệ dữ liệu cá nhân", "356/2025/NĐ-CP", "2026-12-15",
           "https://thuvienphapluat.vn/van-ban/Quyen-dan-su/Nghi-dinh-356-2025-ND-CP-huong-dan-Luat-Bao-ve-du-lieu-ca-nhan-687428.aspx"),
 "L-014": ("サイバーセキュリティ・個人データ保護の罰則", "Nghị định xử phạt an ninh mạng, bảo vệ dữ liệu cá nhân", "330/2026/NĐ-CP", "2026-12-28",
           "https://thuvienphapluat.vn/van-ban/EN/Cong-nghe-thong-tin/Decree-330-2026-ND-CP-penalties-for-administrative-violations-in-fields-of-cybersecurity/724427/tieng-anh.aspx"),
 "L-017": ("労働法典2019", "Bộ luật Lao động 2019", "45/2019/QH14", "2026-12-28",
           "https://thuvienphapluat.vn/hoi-dap-phap-luat/bo-luat-lao-dong-2019-138075990.html"),
 "L-018": ("労働法典の細則（労働条件・労使関係）", "Nghị định hướng dẫn BLLĐ về điều kiện lao động, quan hệ lao động", "145/2020/NĐ-CP", "2026-12-15",
           "https://luatminhkhue.vn/van-ban/nghi-dinh-145-2020-nd-cp.aspx"),
 "L-019": ("健康保険法の改正", "Luật sửa đổi Luật Bảo hiểm y tế", "51/2024/QH15", "2026-12-15",
           "https://thuvienphapluat.vn/van-ban/Bao-hiem/Luat-Bao-hiem-y-te-sua-doi-2024-505750.aspx"),
 "L-020": ("家族控除の決議", "Nghị quyết về mức giảm trừ gia cảnh", "110/2025/UBTVQH15", "2026-12-15",
           "https://luatvietnam.vn/tin-van-ban-moi/chinh-thuc-nang-muc-giam-tru-gia-canh-len-155-trieu-thang-ap-dung-tu-ky-tinh-thue-2026-186-104778-article.html"),
 "L-021": ("労働安全衛生法の改正", "Luật sửa đổi Luật An toàn, vệ sinh lao động", "57/2026/QH16", "2026-12-24",
           "https://luatvietnam.vn/legal-updates/law-amending-the-law-on-occupational-safety-and-health-2026-issued-892-116677-article.html"),
 "L-022": ("電子インボイス・電子証憑の政令", "Nghị định về hóa đơn, chứng từ điện tử", "254/2026/NĐ-CP", "2026-12-15",
           "https://www.ey.com/vi_vn/technical/tax/tax-and-law-updates/nghi-dinh-254-2026-nd-cp-ve-hoa-don-dien-tu-va-chung-tu-dien-tu"),
 "L-031": ("労働法典などの改正（祝日を年13日に）", "Luật sửa đổi BLLĐ (nghỉ lễ 13 ngày/năm)", "52/2026/QH16", "2026-12-24",
           "https://special.nhandan.vn/mot-so-chinh-sach-an-sinh-xa-hoi/index.html"),
 "L-033": ("2026年のベトナム文化の日の休日の決議", "Nghị quyết về ngày nghỉ Ngày Văn hóa Việt Nam năm 2026", "28/2026/QH16", "2026-12-24",
           "https://special.nhandan.vn/mot-so-chinh-sach-an-sinh-xa-hoi/index.html"),
 "L-037": ("健康保険法の細則", "Nghị định hướng dẫn Luật Bảo hiểm y tế", "188/2025/NĐ-CP", "2026-12-28",
           "https://vneconomy.vn/chinh-phu-quyet-dinh-giu-nguyen-muc-dong-bao-hiem-y-te-4-5-luong-co-so.htm"),
 "L-038": ("病気休暇・出産の細則", "Thông tư hướng dẫn chế độ ốm đau, thai sản", "12/2025/TT-BNV", "2026-12-25",
           "https://thuvienphapluat.vn/bulletin/document.aspx?key1=g%3DpNME56a3Tm"),
 "L-040": ("電子労働契約の政令", "Nghị định về hợp đồng lao động điện tử", "337/2025/NĐ-CP", "2026-12-25",
           "https://amis.misa.vn/259491/"),
 "L-041": ("電子労働契約のID付与の通達", "Thông tư về mã định danh HĐLĐ điện tử", "08/2026/TT-BNV", "2026-12-28",
           "https://thuvienphapluat.vn/documents/law.aspx?id=M%3DpBMU9UYzTn"),
 "L-042": ("労働登録の政令", "Nghị định về đăng ký lao động", "318/2025/NĐ-CP", "2026-12-25",
           "https://thuvienphapluat.vn/documents/law.aspx?id=E%3DpnME16ZzTm"),
 "L-043": ("失業保険の細則", "Nghị định hướng dẫn bảo hiểm thất nghiệp", "374/2025/NĐ-CP", "2026-12-25",
           "https://vneconomy.vn/tang-muc-huong-tro-cap-that-nghiep-toi-da-tu-112026-1281915.htm"),
 "L-044": ("基礎給与の政令（2026年7月〜）", "Nghị định về lương cơ sở (từ 7/2026)", "161/2026/NĐ-CP", "2026-12-28",
           "https://luatvietnam.vn/tin-van-ban-moi/chinh-thuc-tang-luong-co-so-len-2530000-dong-thang-tu-01-7-2026-186-109005-article.html"),
 "L-045": ("個人所得税法2025の細則", "Nghị định hướng dẫn Luật Thuế TNCN 2025", "253/2026/NĐ-CP", "2026-12-25",
           "https://www.crowe.com/vn/vi-vn/news/key-changes-to-pit-relating-to-salaries-and-wages-2026"),
 "L-046": ("扶養家族の通達", "Thông tư hướng dẫn về người phụ thuộc", "87/2026/TT-BTC", "2026-12-25",
           "https://www.pwc.com/vn/vn/publications/news-brief/260717-circular-87-personal-income-tax-law.html"),
 "L-047": ("源泉徴収分の四半期申告の通達", "Thông tư về khai thuế khấu trừ theo quý", "89/2026/TT-BTC", "2026-12-25",
           "https://luatvietnam.vn/tin-van-ban-moi/thong-tu-89-2026-tt-btc-chinh-thuc-khai-thue-tncn-theo-quy-doi-voi-tien-luong-tien-cong-186-110493-article.html"),
}
OBL = {  # 法令DB「義務・期限一覧」の確定分（id: 義務ja, 義務vi, 期限ja, 期限vi, 根拠）
 "O-01": ("最低賃金を守る（地域別の月額）", "Tuân thủ lương tối thiểu vùng (theo tháng)", "改定のたび（2027年1月1日から新しい額）", "Mỗi lần điều chỉnh (mức mới từ 01/01/2027)", "政令399/2026"),
 "O-02": ("社会保険・健康保険・失業保険を毎月納める", "Đóng BHXH, BHYT, BHTN hằng tháng", "翌月の末日まで（月ごとに納める場合）", "Chậm nhất ngày cuối tháng sau (nếu đóng hằng tháng)", "社会保険法2024 第34条4項"),
 "O-03": ("労働組合費（社会保険の算定給与総額の2%）を納める", "Đóng kinh phí công đoàn (2% quỹ lương làm căn cứ đóng BHXH)", "翌月の末日まで", "Chậm nhất ngày cuối tháng sau", "政令105/2026"),
 "O-05": ("個人所得税の年末調整（会社が代行）を出す", "Quyết toán thuế TNCN thay cho NLĐ", "翌年3月31日", "31/3 năm sau", "個人所得税法2025・税務管理法"),
 "O-06": ("源泉徴収証明書を電子で発行する", "Phát hành chứng từ khấu trừ thuế điện tử", "従業員の求め・退職時", "Khi NLĐ yêu cầu, khi nghỉ việc", "政令254/2026"),
 "O-07": ("労働者の使用状況を報告する", "Báo cáo tình hình sử dụng lao động", "6月5日より前・12月5日より前", "Trước 05/6 và trước 05/12", "政令145/2020 第4条"),
 "O-08": ("労働衛生（医療）報告を出す", "Báo cáo y tế lao động", "7月5日より前・1月10日より前", "Trước 05/7 và trước 10/01", "保健省 通達19/2016"),
 "O-09": ("労働災害の統計報告を出す", "Báo cáo thống kê tai nạn lao động", "7月5日より前・1月10日より前", "Trước 05/7 và trước 10/01", "政令39/2016 第24条"),
 "O-11": ("就業規則を書面で作り、登録する（従業員10人以上）", "Ban hành nội quy bằng văn bản và đăng ký (từ 10 NLĐ)", "作成（変更）から10日以内に登録", "Đăng ký trong 10 ngày kể từ khi ban hành (sửa đổi)", "労働法典2019 第118・119条"),
 "O-12": ("残業の上限を守り、本人の同意を取る", "Tuân thủ giới hạn làm thêm giờ, lấy sự đồng ý của NLĐ", "月40時間・年200時間（特例300時間）", "40 giờ/tháng, 200 giờ/năm (đặc thù 300 giờ)", "労働法典2019 第107条・政令145/2020 第59〜60条"),
 "O-13": ("年200時間を超える残業の届出", "Thông báo làm thêm trên 200 giờ/năm", "200時間を超える残業を始めてから15日以内", "Trong 15 ngày kể từ khi bắt đầu làm thêm trên 200 giờ", "政令145/2020 第61・62条"),
 "O-14": ("労働者名簿を作り、更新する", "Lập và cập nhật sổ quản lý lao động", "採用・退職・変更のたび", "Mỗi khi tuyển dụng, nghỉ việc, thay đổi", "労働法典2019 第12条"),
 "O-15": ("外国人の労働許可を取得・延長する", "Xin cấp, gia hạn giấy phép lao động cho người nước ngoài", "就労開始前／許可の期限が切れる前", "Trước khi bắt đầu làm việc / trước khi giấy phép hết hạn", "政令219/2025"),
 "O-17": ("個人データの同意を取り、記録する（従業員・応募者）", "Lấy và lưu sự đồng ý về dữ liệu cá nhân (NLĐ, ứng viên)", "収集・利用を始める前", "Trước khi thu thập, sử dụng", "法91/2025・政令356/2025"),
 "O-18": ("データ保護の担当（DPO）を決める", "Chỉ định người phụ trách bảo vệ dữ liệu (DPO)", "法律の施行（2026年1月）から（中小企業は2031年1月まで猶予）", "Từ khi luật có hiệu lực (01/2026); DN nhỏ được lùi đến 01/2031", "政令356/2025 第41条"),
}
TOOLS = {
 "minwage": ("tools/minwage/index.html", "最低賃金チェック", "Kiểm tra lương tối thiểu"),
 "calc": ("tools/calc/index.html", "計算ツール（手取り・残業代・社会保険・退職手当など）", "Công cụ tính (lương thực nhận, làm thêm, BHXH, trợ cấp thôi việc…)"),
 "reports": ("tools/reports/index.html", "HRカレンダー（年次報告の予定と提出準備）", "Lịch HR (lịch báo cáo và chuẩn bị nộp)"),
 "docs": ("tools/docs/index.html", "書式・テンプレート", "Biểu mẫu"),
 "check": ("tools/check/index.html", "自社チェック", "Tự kiểm tra doanh nghiệp"),
}
LC = "L-017"
# 用語 → (根拠[(法令, 条文ja, 条文vi)], 義務, ツール)
MAP = {
 "minimum-wage": ([("L-001", "", "")], ["O-01"], ["minwage", "calc"]),
 "wage-regions": ([("L-001", "付録（地域の一覧）", "Phụ lục (danh mục địa bàn)")], ["O-01"], ["minwage"]),
 "base-salary": ([("L-044", "", "")], ["O-02"], ["calc"]),
 "premium-pay": ([(LC, "第98条", "Điều 98")], ["O-12"], ["calc"]),
 "overtime": ([(LC, "第98・107条", "Điều 98, 107"), ("L-018", "第59〜62条", "Điều 59–62")], ["O-12", "O-13"], ["calc"]),
 "night-work": ([(LC, "第98・106条", "Điều 98, 106")], [], ["calc"]),
 "compulsory-si": ([("L-006", "", ""), ("L-007", "", "")], ["O-02", "O-14"], ["calc"]),
 "health-insurance": ([("L-019", "", ""), ("L-037", "", "")], ["O-02"], ["calc"]),
 "unemployment-insurance": ([("L-003", "", ""), ("L-043", "", "")], ["O-02"], ["calc"]),
 "unemployment-benefit": ([("L-003", "", ""), ("L-043", "", "")], [], []),
 "si-salary-base": ([("L-006", "第31条", "Điều 31"), ("L-007", "", "")], ["O-02"], ["calc"]),
 "si-cap": ([("L-006", "第7・31条", "Điều 7, 31"), ("L-044", "", "")], ["O-02"], ["calc"]),
 "late-payment": ([("L-006", "第34条4項", "Khoản 4 Điều 34"), ("L-008", "", "")], ["O-02", "O-03"], []),
 "sickness-benefit": ([("L-006", "", ""), ("L-038", "", "")], [], []),
 "maternity-benefit": ([("L-006", "", ""), ("L-038", "", "")], [], []),
 "labor-registration": ([("L-042", "", "")], ["O-14"], []),
 "pit": ([("L-009", "", ""), ("L-045", "", "")], ["O-05", "O-06"], ["calc"]),
 "withholding": ([("L-009", "", ""), ("L-047", "", "")], ["O-05", "O-06"], []),
 "tax-finalization": ([("L-009", "", "")], ["O-05"], []),
 "personal-deduction": ([("L-020", "", "")], ["O-05"], ["calc"]),
 "dependent-deduction": ([("L-020", "", "")], ["O-05"], ["calc"]),
 "dependents": ([("L-046", "", "")], ["O-05"], []),
 "progressive-tax": ([("L-009", "", "")], [], ["calc"]),
 "tax-period": ([("L-020", "", "")], [], []),
 "withholding-certificate": ([("L-022", "", "")], ["O-06"], []),
 "digital-signature": ([("L-022", "", ""), ("L-040", "", "")], ["O-06"], []),
 "vneid": ([("L-041", "", "")], [], []),
 "labor-contract": ([(LC, "", "")], ["O-14"], ["docs"]),
 "indefinite-contract": ([(LC, "第20条", "Điều 20")], [], ["docs"]),
 "fixed-term-contract": ([(LC, "第20条", "Điều 20")], [], ["docs"]),
 "probation": ([(LC, "第25・26条", "Điều 25, 26"), ("L-007", "", "")], [], ["docs"]),
 "e-contract": ([("L-040", "", ""), ("L-041", "", "")], [], []),
 "work-rules": ([(LC, "第118・119条", "Điều 118, 119")], ["O-11"], []),
 "collective-agreement": ([(LC, "", "")], [], []),
 "severance": ([(LC, "第46条", "Điều 46"), ("L-018", "第8条", "Điều 8")], [], ["calc"]),
 "notice-period": ([(LC, "第35・36条", "Điều 35, 36"), ("L-018", "", "")], [], []),
 "unilateral-termination": ([(LC, "第35・36条", "Điều 35, 36")], [], []),
 "annual-leave": ([(LC, "第113・114条", "Điều 113, 114")], [], []),
 "public-holidays": ([(LC, "第112条", "Điều 112"), ("L-031", "", ""), ("L-033", "", "")], [], []),
 "compensatory-day": ([(LC, "第112条", "Điều 112")], [], []),
 "trade-union": ([("L-010", "", "")], ["O-03"], []),
 "union-fee": ([("L-010", "", ""), ("L-011", "", "")], ["O-03"], []),
 "work-permit": ([("L-005", "", "")], ["O-15"], []),
 "wp-exemption": ([("L-005", "", "")], ["O-15"], []),
 "demand-approval": ([("L-005", "", "")], ["O-15"], []),
 "personal-data": ([("L-012", "", ""), ("L-013", "", "")], ["O-17", "O-18"], []),
 "sensitive-data": ([("L-012", "", ""), ("L-013", "", "")], ["O-17"], []),
 "consent": ([("L-012", "", ""), ("L-013", "", "")], ["O-17"], []),
 "controller-processor": ([("L-012", "", ""), ("L-013", "", "")], ["O-18"], []),
 "administrative-fine": ([("L-008", "", ""), ("L-014", "", "")], [], []),
 "ohs": ([("L-021", "", "")], ["O-09"], ["reports"]),
 "ohs-training": ([("L-021", "", "")], [], []),
 "work-accident": ([("L-021", "", "")], ["O-09"], ["reports"]),
 "periodic-report": ([("L-018", "第4条", "Điều 4")], ["O-07", "O-08", "O-09"], ["reports"]),
}
REG = lambda a, b, c, d: [["地域I", "Vùng I", a], ["地域II", "Vùng II", b], ["地域III", "Vùng III", c], ["地域IV", "Vùng IV", d]]
# 数字の移り変わり（法令DBの確定データ・承認済みの記事にある数字だけ）
HISTORY = {
 "minimum-wage": {"unit_ja": "月額（ドン）", "unit_vi": "Mức tháng (đồng)", "cols": [
     {"from": "2026-01-01", "law": "L-002", "vals": ["5,310,000", "4,730,000", "4,140,000", "3,700,000"]},
     {"from": "2027-01-01", "law": "L-001", "vals": ["5,700,000", "5,080,000", "4,450,000", "4,040,000"]}],
     "rows": [["地域I", "Vùng I"], ["地域II", "Vùng II"], ["地域III", "Vùng III"], ["地域IV", "Vùng IV"]]},
 "base-salary": {"unit_ja": "月額（ドン）", "unit_vi": "Mức tháng (đồng)", "cols": [
     {"from_ja": "2026年6月まで", "from_vi": "Đến 6/2026", "vals": ["2,340,000"]},
     {"from": "2026-07-01", "law": "L-044", "vals": ["2,530,000"]}], "rows": [["基礎給与", "Lương cơ sở"]]},
 "si-cap": {"unit_ja": "月額（ドン）", "unit_vi": "Mức tháng (đồng)", "cols": [
     {"from_ja": "2026年6月まで", "from_vi": "Đến 6/2026", "vals": ["46,800,000"]},
     {"from": "2026-07-01", "law": "L-044", "vals": ["50,600,000"]}], "rows": [["社会保険・健康保険の算定上限（基礎給与の20倍）", "Mức trần BHXH, BHYT (20 lần lương cơ sở)"]]},
 "personal-deduction": {"unit_ja": "月額（ドン）", "unit_vi": "Mức tháng (đồng)", "cols": [
     {"from_ja": "2025年の課税期間まで", "from_vi": "Đến kỳ tính thuế 2025", "vals": ["11,000,000"]},
     {"from_ja": "2026年の課税期間から", "from_vi": "Từ kỳ tính thuế 2026", "law": "L-020", "vals": ["15,500,000"]}], "rows": [["基礎控除（本人）", "Giảm trừ bản thân"]]},
 "dependent-deduction": {"unit_ja": "月額（ドン）", "unit_vi": "Mức tháng (đồng)", "cols": [
     {"from_ja": "2025年の課税期間まで", "from_vi": "Đến kỳ tính thuế 2025", "vals": ["4,400,000"]},
     {"from_ja": "2026年の課税期間から", "from_vi": "Từ kỳ tính thuế 2026", "law": "L-020", "vals": ["6,200,000"]}], "rows": [["扶養控除（1人あたり）", "Giảm trừ mỗi người phụ thuộc"]]},
 "dependents": {"unit_ja": "月額（ドン）", "unit_vi": "Mức tháng (đồng)", "cols": [
     {"from_ja": "前", "from_vi": "Trước", "vals": ["1,000,000"]},
     {"from": "2026-07-01", "law": "L-046", "vals": ["3,000,000"]}], "rows": [["扶養家族と認められる所得の上限", "Ngưỡng thu nhập của người phụ thuộc"]]},
 "public-holidays": {"unit_ja": "日数", "unit_vi": "Số ngày", "cols": [
     {"from": "2021-01-01", "law": "L-017", "vals": ["11"]},
     {"from_ja": "2026年", "from_vi": "Năm 2026", "law": "L-033", "vals": ["12"]},
     {"from": "2027-03-01", "law": "L-031", "vals": ["13"]}], "rows": [["有給の祝日・テト（年）", "Nghỉ lễ, Tết hưởng lương (năm)"]]},
}
HISTORY["wage-regions"] = HISTORY["minimum-wage"]
# 日本との違い（日本語ページだけ。代表の確認前は出さない）
JP = {
 "severance": (["ベトナム：法律で決まった支払い。12か月以上続けて働いた人に、1年につき賃金の半月分（失業保険に入っていた期間などは年数から除く）。",
                "日本：退職金は法律で払う義務がなく、払うかどうか・いくらかは会社が就業規則などで決める。"],
               "「うちは退職金の制度がない」という日本の感覚では通らない。条件に当たる人には払う義務がある。", "日本：労働基準法 第89条（退職手当を定める場合は就業規則に書く）"),
 "probation": (["ベトナム：仕事の種類ごとに長さの上限（6営業日〜180日）があり、1つの仕事で試用は1回だけ。試用中の賃金はその仕事の賃金の85%以上。",
                "日本：法律に試用期間の長さの上限や、試用中の賃金の下限の決まりはない（会社が決める）。"],
               "日本の感覚で長めに決めると、ベトナムでは上限を超えることがある。", "日本：労働基準法 第21条（14日を超えて使用した場合の解雇予告）"),
 "fixed-term-contract": (["ベトナム：期間の定めのある労働契約は最長36か月。",
                          "日本：1回の契約期間の上限は原則3年（高度の専門職・60歳以上は5年）。"],
                         "上限も更新の扱いもちがうので、日本の契約書のひな形をそのまま使わない。", "日本：労働基準法 第14条"),
 "notice-period": (["ベトナム：会社からも従業員からも同じ日数の予告が要る（期間の定めのない契約45日・12〜36か月の契約30日・12か月未満3営業日）。",
                    "日本：会社からの解雇は30日前の予告（または予告手当）。従業員からの退職は、期間の定めがなければ2週間前（民法）。"],
                   "ベトナムでは辞める側の従業員にも、期間の定めのない契約なら45日の予告が要る。", "日本：労働基準法 第20条・民法 第627条"),
 "overtime": (["ベトナム：法律の上限は1日12時間・月40時間・年200時間（特例300時間）。残業のたびに本人の同意が要る。",
               "日本：36協定を結び、原則月45時間・年360時間まで（特別条項で年720時間まで）。"],
              "月の上限は日本より低い。日本の運用のまま月45時間まで残業させると、ベトナムでは上限を超える。", "日本：労働基準法 第36条"),
 "premium-pay": (["ベトナム：平日150%以上・週休日200%以上・祝日テト300%以上。賃金全体に対する率。",
                  "日本：時間外25%以上（月60時間を超える分は50%以上）・休日35%以上の「割増分」の率。"],
                 "ベトナムの150%は「1.5倍」、日本の25%は「1.25倍」。数字の意味がちがう。", "日本：労働基準法 第37条"),
 "night-work": (["ベトナム：深夜は22時〜翌6時。通常の賃金に30%以上を上乗せ。",
                 "日本：深夜は22時〜翌5時。25%以上の割増。"],
                "時間帯（翌6時まで）と率（30%）の両方がちがう。", "日本：労働基準法 第37条4項"),
 "annual-leave": (["ベトナム：同じ会社で12か月働くと12日（未成年・障害者・重労働などは14日）。5年ごとに1日増える。",
                   "日本：6か月続けて8割以上出勤すると10日。勤続年数で増え、最大20日。年5日は会社が取らせる義務がある。"],
                  "もらえるまでの期間と日数の増え方がちがう。", "日本：労働基準法 第39条"),
 "minimum-wage": (["ベトナム：地域I〜IVの4区分で、職場がある坊・社で決まる。月額と時間額がある。",
                   "日本：都道府県ごとに時間額で決まる。"],
                  "同じ省・市の中でも、場所によって地域がちがうことがある。", "日本：最低賃金法"),
 "work-rules": (["ベトナム：従業員10人以上なら書面で作り、作成（変更）から10日以内に省の担当機関に登録する。",
                 "日本：常時10人以上なら作成し、労働基準監督署に届け出る。"],
                "人数の基準は同じだが、届け先と期限がちがう。日本語の規則を訳しただけでは登録できないことがある。", "日本：労働基準法 第89条"),
 "union-fee": (["ベトナム：組合がなくても、社会保険の算定給与総額の2%を会社が納める。",
                "日本：会社がこのような費用を納める義務はない（組合費は組合員が払う）。"],
               "日本にない費用なので、本社の予算に入っていないことがある。", "日本：該当する制度なし"),
}

(ROOT / "content" / "laws.json").write_text(json.dumps(
    {k: {"name_ja": a, "name_vi": b, "no": c, "checked": d, "url": e} for k, (a, b, c, d, e) in LAWS.items()},
    ensure_ascii=False, indent=1), encoding="utf-8")
(ROOT / "content" / "obligations.json").write_text(json.dumps(
    {k: {"name_ja": a, "name_vi": b, "due_ja": c, "due_vi": d, "basis_ja": e} for k, (a, b, c, d, e) in OBL.items()},
    ensure_ascii=False, indent=1), encoding="utf-8")
for f in sorted((ROOT / "content" / "glossary").glob("*.json")):
    d = json.loads(f.read_text())
    tid = d["id"]
    if tid in MAP:
        refs, obl, tools = MAP[tid]
        d["law_refs"] = [{"law": l, "art_ja": a, "art_vi": v} for l, a, v in refs]
        d["procedures"] = obl
        d["tools"] = tools
    if tid in HISTORY:
        d["history"] = HISTORY[tid]
    if tid in JP:
        pts, take, basis = JP[tid]
        d["jp_diff_ja"] = {"points": pts, "takeaway": take, "basis": basis}
        d.setdefault("jp_diff_approved", False)
    d.setdefault("misconceptions", [])   # 実際の相談で出た誤解だけ（一次情報ストックから）。AIで作らない
    f.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(len(MAP), len(HISTORY), len(JP))
