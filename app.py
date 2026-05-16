import streamlit as st
import pandas as pd
from datetime import datetime
import requests

# Cấu hình trang web
st.set_page_config(page_title="Hệ thống Quản lý Trung tâm", layout="wide")

# --- 1. CẤU HÌNH ĐƯỜNG DẪN KẾT NỐI ---
LINK_SHEETS = "https://docs.google.com/spreadsheets/d/1tIiji9eeiwMT-fK4pVWXP9T_SYuQeFQ1LNSZETTK6wM/edit?usp=sharing"
URL_WEB_APP = "https://script.google.com/macros/s/AKfycbwo8iwLKSkDoUGqx4yRFtqArUk7-xH7IMDaB7aS52MukALRCzaAkhL03KAvRH3vGjvRLg/exec"

# Hàm đọc dữ liệu từ Google Sheets
def lay_du_lieu_tu_sheets(link, ten_tab):
    try:
        link_csv = link.split("/edit")[0] + f"/gviz/tq?tqx=out:csv&sheet={ten_tab}"
        df = pd.read_csv(link_csv)
        df.columns = df.columns.str.strip()
        return df
    except Exception as e:
        # Nếu tab chưa có dữ liệu thì trả về DataFrame rỗng thay vì dừng chương trình
        return pd.DataFrame()

# --- 2. THANH ĐIỀU HƯỚNG BÊN TRÁI (SIDEBAR) ---
st.sidebar.title("Menu Quản Lý")
chuc_nang = st.sidebar.radio("Chọn chức năng:", ["Điểm Danh Hàng Ngày", "Thống Kê Học Phí"])

# --- CHỨC NĂNG 1: ĐIỂM DANH HÀNG NGÀY ---
if chuc_nang == "Điểm Danh Hàng Ngày":
    st.title("Chức Năng Điểm Danh Học Viên")
    st.write("---")
    
    df_hv = lay_du_lieu_tu_sheets(LINK_SHEETS, "HocVien")
    if not df_hv.empty:
        col_lop = [c for c in df_hv.columns if "lớp" in c.lower() or "lop" in c.lower()][0]
        list_lop = df_hv[col_lop].dropna().unique()
        
        col1, col2 = st.columns(2)
        with col1:
            lop_chon = st.selectbox("Chọn lớp học điểm danh:", list_lop)
        with col2:
            ngay_diem_danh = st.date_input("Ngày điểm danh:", datetime.now())
            
        hv_theo_lop = df_hv[df_hv[col_lop] == lop_chon].copy()
        st.subheader(f"Danh sách học viên lớp: {lop_chon}")
        
        danh_sach_cap_nhat = []
        t_col1, t_col2, t_col3, t_col4 = st.columns([1, 2, 3, 3])
        t_col1.markdown("**Mã HV**")
        t_col2.markdown("**Họ và tên**")
        t_col3.markdown("**Trạng thái điểm danh**")
        t_col4.markdown("**Ghi chú thêm**")
        
        col_ma = [c for c in df_hv.columns if "mã" in c.lower() or "ma" in c.lower()][0]
        col_ten = [c for c in df_hv.columns if "tên" in c.lower() or "ten" in c.lower()][0]
        
        for index, row in hv_theo_lop.iterrows():
            c1, c2, c3, c4 = st.columns([1, 2, 3, 3])
            ma_hv = row[col_ma]
            ho_ten = row[col_ten]
            
            c1.text(ma_hv)
            c2.text(ho_ten)
            
            trang_thai = c3.radio(f"Trạng thái {ma_hv}", ["Có mặt", "Vắng", "Muộn"], horizontal=True, label_visibility="collapsed", key=f"status_{ma_hv}")
            ghi_chu = c4.text_input(f"Ghi chú {ma_hv}", label_visibility="collapsed", key=f"note_{ma_hv}")
            
            danh_sach_cap_nhat.append({
                "Ngày": ngay_diem_danh.strftime("%Y-%m-%d"),
                "Lớp học": lop_chon,
                "Mã HV": ma_hv,
                "Họ tên": ho_ten,
                "Trạng thái": trang_thai,
                "Ghi chú": ghi_chu
            })
        
        st.write("---")
        if st.button("Xác Nhận & Lưu Điểm Danh", type="primary", use_container_width=True):
            df_new_records = pd.DataFrame(danh_sach_cap_nhat)
            df_new_records = df_new_records.rename(columns={"Lớp học": "Lớp_học", "Mã HV": "Mã_HV", "Họ tên": "Họ_tên", "Trạng thái": "Trạng_thái", "Ghi chú": "Ghi_chú"})
            
            goi_tin = {"type": "DIEM_DANH", "records": df_new_records.to_dict(orient='records')}
            
            try:
                response = requests.post(URL_WEB_APP, json=goi_tin)
                if response.status_code == 200:
                    st.success("Đã lưu thành công dữ liệu điểm danh vào Google Sheets!")
                    st.balloons()
            except Exception as e:
                st.error(f"Lỗi kết nối: {str(e)}")

# --- CHỨC NĂNG 2: THỐNG KÊ & THEO DÕI ĐÓNG HỌC PHÍ ---
elif chuc_nang == "Thống Kê Học Phí":
    st.title("Hệ Thống Quản Lý & Theo Dõi Học Phí")
    st.write("---")
    
    df_hv = lay_du_lieu_tu_sheets(LINK_SHEETS, "HocVien")
    df_dd = lay_du_lieu_tu_sheets(LINK_SHEETS, "DiemDanh")
    df_lh = lay_du_lieu_tu_sheets(LINK_SHEETS, "LopHoc")
    df_hp_goc = lay_du_lieu_tu_sheets(LINK_SHEETS, "HocPhi")
    
    c_hv_lop = [c for c in df_hv.columns if "lớp" in c.lower() or "lop" in c.lower()][0]
    list_lop = df_hv[c_hv_lop].dropna().unique()
    
    col1, col2 = st.columns(2)
    with col1:
        thang_chon = st.selectbox("Chọn Tháng cần tính học phí:", ["05", "01", "02", "03", "04", "06", "07", "08", "09", "10", "11", "12"])
    with col2:
        lop_hoc_fee = st.selectbox("Chọn lớp cần tính phí:", list_lop)
        
    c_dd_ngay = [c for c in df_dd.columns if "ngày" in c.lower() or "ngay" in c.lower()][0] if not df_dd.empty else ""
    c_dd_lop = [c for c in df_dd.columns if "lớp" in c.lower() or "lop" in c.lower()][0] if not df_dd.empty else ""
    c_dd_trangthai = [c for c in df_dd.columns if "trạng" in c.lower() or "trang" in c.lower()][0] if not df_dd.empty else ""
    c_dd_ma = [c for c in df_dd.columns if "mã" in c.lower() or "ma" in c.lower()][0] if not df_dd.empty else ""
    
    if not df_dd.empty and c_dd_ngay in df_dd.columns:
        df_dd['Tháng_Tam'] = df_dd[c_dd_ngay].astype(str).str.split("-").str[1]
        dd_loc = df_dd[(df_dd[c_dd_lop].astype(str) == str(lop_hoc_fee)) & (df_dd['Tháng_Tam'] == thang_chon)]
        
        if not dd_loc.empty:
            buoi_hoc_df = dd_loc[dd_loc[c_dd_trangthai].isin(["Có mặt", "Muộn"])].groupby(c_dd_ma).size().reset_index(name="Số buổi học")
            buoi_hoc_df = buoi_hoc_df.rename(columns={c_dd_ma: "Mã HV TRÙNG"})
        else:
            buoi_hoc_df = pd.DataFrame(columns=["Mã HV TRÙNG", "Số buổi học"])
            
        c_lh_lop = [c for c in df_lh.columns if "lớp" in c.lower() or "lop" in c.lower()][0]
        c_lh_gia = [c for c in df_lh.columns if "phí" in c.lower() or "phi" in c.lower()][0]
        gia_lop = df_lh[df_lh[c_lh_lop].astype(str) == str(lop_hoc_fee)][c_lh_gia].values
        don_gia = int(gia_lop[0]) if len(gia_lop) > 0 else 0
        
        c_hv_ma = [c for c in df_hv.columns if "mã" in c.lower() or "ma" in c.lower()][0]
        c_hv_ten = [c for c in df_hv.columns if "tên" in c.lower() or "ten" in c.lower()][0]
        hv_lop = df_hv[df_hv[c_hv_lop] == lop_hoc_fee][[c_hv_ma, c_hv_ten]].copy()
        hv_lop = hv_lop.rename(columns={c_hv_ma: "Mã HV", c_hv_ten: "Họ tên"})
        
        thong_ke_fee = pd.merge(hv_lop, buoi_hoc_df, left_on="Mã HV", right_on="Mã HV TRÙNG", how="left")
        thong_ke_fee["Số buổi học"] = thong_ke_fee["Số buổi học"].fillna(0).astype(int)
        thong_ke_fee["Tổng học phí (VND)"] = thong_ke_fee["Số buổi học"] * don_gia
        
        if "Mã HV TRÙNG" in thong_ke_fee.columns:
            thong_ke_fee = thong_ke_fee.drop(columns=["Mã HV TRÙNG"])
            
        st.subheader(f"Bảng tính học phí lớp {lop_hoc_fee} - Tháng {thang_chon}")
        st.caption(f"Đơn giá: {don_gia:,}đ/buổi")
        
        # --- ĐỌC TRẠNG THÁI ĐÃ ĐÓNG TỪ SHEET HOCPHI (NẾU CÓ) ---
        dict_trang_thai_cu = {}
        if not df_hp_goc.empty and "Mã_HV" in df_hp_goc.columns:
            # Lọc trạng thái cũ của đúng tháng và lớp này
            df_hp_loc = df_hp_goc[(df_hp_goc["Tháng"].astype(str).str.zfill(2) == thang_chon) & (df_hp_goc["Lớp_học"].astype(str) == str(lop_hoc_fee))]
            for _, r in df_hp_loc.iterrows():
                dict_trang_thai_cu[str(r["Mã_HV"])] = r["Trạng_thái_đóng_phí"]

        # --- TẠO GIAO DIỆN ĐIỀU CHỈNH TRẠNG THÁI ĐÓNG PHÍ ĐỘNG ---
        danh_sach_ghi_hoc_phi = []
        
        # Hiển thị tiêu đề cột
        h_c1, h_c2, h_c3, h_c4, h_c5 = st.columns([1, 2, 1, 2, 2])
        h_c1.markdown("**Mã HV**")
        h_c2.markdown("**Họ tên**")
        h_c3.markdown("**Số buổi**")
        h_c4.markdown("**Thành tiền**")
        h_c5.markdown("**Trạng thái đóng học phí**")
        st.write("---")
        
        for index, row in thong_ke_fee.iterrows():
            c1, c2, c3, c4, c5 = st.columns([1, 2, 1, 2, 2])
            m_id = str(row["Mã HV"])
            t_ten = row["Họ tên"]
            s_buoi = row["Số buổi học"]
            t_tien = row["Tổng học phí (VND)"]
            
            c1.text(m_id)
            c2.text(t_ten)
            c3.text(str(s_buoi))
            c4.text(f"{t_tien:,}đ")
            
            # Xác định giá trị mặc định dựa trên dữ liệu cũ đã lưu ở Sheets
            index_mac_dinh = 0
            if m_id in dict_trang_thai_cu:
                index_mac_dinh = 1 if dict_trang_thai_cu[m_id] == "Đã đóng" else 0
            
            tt_dong_phi = c5.radio(
                f"HP_{m_id}",
                ["Chưa đóng", "Đã đóng"],
                index=index_mac_dinh,
                horizontal=True,
                label_visibility="collapsed",
                key=f"hp_status_{m_id}"
            )
            
            danh_sach_ghi_hoc_phi.append({
                "Tháng": thang_chon,
                "Lớp_học": lop_hoc_fee,
                "Mã_HV": m_id,
                "Họ_tên": t_ten,
                "Trạng_thái_đóng_phí": tt_dong_phi
            })
            
        st.write("---")
        # --- HIỂN THỊ BẢNG ĐỘNG LÊN WEB ---
        # (Đoạn này thay cho dòng st.dataframe cũ để hiển thị giao diện tùy biến nút chọn)
        # Hệ thống đã tự động hiển thị danh sách qua các cột động phía trên
        
        st.write("---")
        
        # 1. Tính toán tổng số tiền dự kiến của cả lớp
        tong_tien_lop = thong_ke_fee["Tổng học phí (VND)"].sum()
        st.info(f"💰 **Tổng học phí dự kiến thu được của lớp {lop_hoc_fee} trong Tháng {thang_chon}:** {tong_tien_lop:,} VND")
        
        # 2. Nút nhấn cập nhật trạng thái đóng học phí về Google Sheets
        if st.button("Cập Nhật Trạng Thái Đóng Phí", type="primary", use_container_width=True):
            goi_tin_hp = {
                "type": "DONG_HOC_PHI",
                "thang": thang_chon,
                "lop": lop_hoc_fee,
                "records": danh_sach_ghi_hoc_phi
            }
            try:
                response = requests.post(URL_WEB_APP, json=goi_tin_hp)
                if response.status_code == 200:
                    st.success(f"Đã cập nhật trạng thái đóng học phí lớp {lop_hoc_fee} tháng {thang_chon} lên Google Sheets thành công!")
                    st.balloons()
                    # Tự động tải lại trang để nạp dữ liệu mới nhất
                    st.rerun()
                else:
                    st.error("Cập nhật thất bại, vui lòng kiểm tra lại kết nối Web App.")
            except Exception as e:
                st.error(f"Lỗi khi gửi dữ liệu học phí: {str(e)}")
    else:
        st.error("Chưa có cấu hình dữ liệu trong tab HocVien.")