import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import streamlit as st


PROJECT_DIR = Path(__file__).resolve().parent.parent
RESULTS_DIR = PROJECT_DIR / "results_nhom20"
SAMPLE_ROWS = {"Online": 3020, "Store": 7325, "Hybrid": 11404}
CLASS_DESCRIPTIONS = {
    "Online": "Ưu tiên mua sắm trực tuyến.",
    "Store": "Ưu tiên mua sắm tại cửa hàng.",
    "Hybrid": "Kết hợp mua sắm trực tuyến và tại cửa hàng.",
}
EDITABLE_FIELDS = (
    ("monthly_online_orders", "Số đơn online mỗi tháng", 1),
    ("monthly_store_visits", "Lượt ghé cửa hàng mỗi tháng", 1),
    ("avg_online_spend", "Chi trung bình online", 1000),
    ("avg_store_spend", "Chi trung bình tại cửa hàng", 1000),
)
PROFILE_FIELDS = (
    ("age", "Tuổi"),
    ("monthly_income", "Thu nhập mỗi tháng"),
    ("gender", "Giới tính"),
    ("city_tier", "Phân hạng thành phố"),
    ("daily_internet_hours", "Số giờ dùng Internet mỗi ngày"),
    ("smartphone_usage_years", "Số năm dùng điện thoại thông minh"),
    ("social_media_hours", "Số giờ dùng mạng xã hội"),
    ("online_payment_trust_score", "Mức độ tin tưởng thanh toán online"),
    ("tech_savvy_score", "Mức độ thành thạo công nghệ"),
    ("discount_sensitivity", "Mức độ nhạy với giảm giá"),
    ("delivery_fee_sensitivity", "Mức độ nhạy với phí giao hàng"),
    ("free_return_importance", "Mức độ coi trọng việc trả hàng miễn phí"),
    ("impulse_buying_score", "Xu hướng mua hàng bốc đồng"),
    ("need_touch_feel_score", "Nhu cầu xem và chạm thử sản phẩm"),
    ("environmental_awareness", "Mức độ quan tâm đến môi trường"),
    ("time_pressure_level", "Mức độ áp lực thời gian"),
    ("return_frequency", "Tần suất trả hàng"),
    ("avg_delivery_days", "Thời gian giao hàng trung bình (ngày)"),
    ("product_availability_online", "Mức độ sẵn có của sản phẩm online"),
    ("brand_loyalty_score", "Mức độ trung thành với thương hiệu"),
)
CATEGORY_LABELS = {
    "Female": "Nữ",
    "Male": "Nam",
    "Other": "Khác",
    "Tier 1": "Hạng 1",
    "Tier 2": "Hạng 2",
    "Tier 3": "Hạng 3",
}
CATEGORY_OPTIONS = {
    "gender": ("Female", "Male", "Other"),
    "city_tier": ("Tier 1", "Tier 2", "Tier 3"),
}
FEATURE_DETAILS = (
    ("spend_gap", "Chênh lệch mức chi", "Mức chi online trừ mức chi tại cửa hàng."),
    ("spend_sum", "Tổng hai mức chi", "Cộng hai mức chi trung bình của hồ sơ."),
    ("spend_balance", "Cân bằng chi tiêu", "Càng gần 1, mức chi ở hai kênh càng giống nhau."),
    ("online_order_share", "Tỷ trọng đơn online", "Số đơn online chia tổng số đơn online và lượt ghé cửa hàng."),
    ("activity_gap", "Chênh lệch hoạt động", "Số đơn online trừ số lượt ghé cửa hàng mỗi tháng."),
    ("active_both", "Hoạt động ở cả hai kênh", "Cả số đơn online và lượt ghé cửa hàng đều lớn hơn 0."),
)


@st.cache_resource(show_spinner="Đang tải mô hình…")
def load_demo():
    metadata = json.loads((RESULTS_DIR / "metadata.json").read_text(encoding="utf-8-sig"))
    scenario = metadata["scenarios"]["D"]
    pipeline = joblib.load(RESULTS_DIR / "pipeline_D.joblib")
    if list(pipeline.feature_names_in_) != scenario["feature_order"]:
        raise ValueError("Thứ tự cột của pipeline D khác với metadata.")
    samples = pd.read_csv(PROJECT_DIR / "dataset.csv").loc[list(SAMPLE_ROWS.values())]
    if samples["shopping_preference"].tolist() != list(SAMPLE_ROWS):
        raise ValueError("Các hồ sơ mẫu không còn khớp với dataset.csv của nhóm.")
    test_scores = pd.read_csv(RESULTS_DIR / "test_results.csv").set_index("scenario").loc["D"]
    return metadata, pipeline, samples, test_scores


def add_features(frame: pd.DataFrame) -> pd.DataFrame:
    """Tính sáu đặc trưng theo hàm add_features trong IT3190_Nhom20.ipynb."""
    result = frame.copy()
    online = frame["avg_online_spend"]
    store = frame["avg_store_spend"]
    orders = frame["monthly_online_orders"]
    visits = frame["monthly_store_visits"]
    spend = online + store
    activity = orders + visits
    result["spend_gap"] = online - store
    result["spend_balance"] = (1 - (online - store).abs() / spend.replace(0, np.nan)).mask(spend.eq(0), 0)
    result["spend_sum"] = spend
    result["online_order_share"] = (orders / activity.replace(0, np.nan)).mask(activity.eq(0), 0)
    result["activity_gap"] = orders - visits
    result["active_both"] = (orders.gt(0) & visits.gt(0)).astype(float).mask(activity.isna())
    return result


def vi_number(value: float, decimals: int = 0) -> str:
    return format(value, f",.{decimals}f").translate(str.maketrans(",.", ".,"))


def format_profile_value(value: str | int | float | None) -> str:
    if value is None or pd.isna(value):
        return "Thiếu dữ liệu"
    if isinstance(value, str):
        return CATEGORY_LABELS.get(value, value)
    if isinstance(value, float):
        return vi_number(value, 1)
    return vi_number(value)


def profile_input(field: str, label: str, value: str | int | float, key: str) -> str | int | float | None:
    if field in CATEGORY_OPTIONS:
        options = CATEGORY_OPTIONS[field]
        if isinstance(value, str) and value not in options:
            options = (*options, value)
        index = options.index(value) if isinstance(value, str) else None
        return st.selectbox(label, options, index=index, format_func=format_profile_value, key=key)

    if isinstance(value, float):
        default = None if pd.isna(value) else value
        return st.number_input(label, min_value=0.0, value=default, step=0.1, key=key)
    return st.number_input(label, min_value=0, value=int(value), step=1, key=key)


def format_features(values: pd.Series) -> dict[str, str]:
    return {
        "spend_gap": vi_number(values["spend_gap"]),
        "spend_sum": vi_number(values["spend_sum"]),
        "spend_balance": vi_number(values["spend_balance"], 3),
        "online_order_share": f"{vi_number(values['online_order_share'] * 100, 1)}%",
        "activity_gap": vi_number(values["activity_gap"]),
        "active_both": "Có" if values["active_both"] else "Không",
    }


def clear_prediction() -> None:
    st.session_state["submitted_prediction"] = None


def reset_profile(sample_label: str, profile: dict[str, str | int | float]) -> None:
    for field, value in profile.items():
        st.session_state[f"{sample_label.lower()}_{field}"] = None if pd.isna(value) else value
    clear_prediction()


st.set_page_config(page_title="Sở thích kênh mua sắm · Nhóm 20", page_icon=":material/shopping_bag:", layout="wide")
st.session_state.setdefault("submitted_prediction", None)

with st.container(horizontal_alignment="center"):
    with st.container(width=1140):
        with st.container(gap=None):
            st.caption("IT3190 · Nhóm 20")
            st.title("Sở thích kênh mua sắm")
            st.markdown("Mô hình phân loại hồ sơ khách hàng thành ba nhóm **Online**, **Store** và **Hybrid**.")

        try:
            metadata, pipeline, samples, test_scores = load_demo()
        except (OSError, ValueError, KeyError, IndexError) as error:
            st.error(
                f"{error}\n\nHãy giữ thư mục demo cạnh dataset.csv và results_nhom20, "
                "rồi chạy bằng môi trường Python trong README.txt.",
                title="Không tải được dữ liệu hoặc mô hình",
            )
            st.stop()

        input_column, result_column = st.columns([1.3, 1], gap="medium", border=True)
        with input_column:
            st.header("Hồ sơ đầu vào", icon=":material/person:")
            sample_label = st.segmented_control(
                "Chọn hồ sơ mẫu",
                list(SAMPLE_ROWS),
                default="Hybrid",
                required=True,
                key="sample_label",
                on_change=clear_prediction,
                wrap=True,
            )
            assert sample_label in SAMPLE_ROWS
            sample_id = SAMPLE_ROWS[sample_label]
            profile = samples.loc[sample_id].to_dict()
            label_in_data = profile.pop("shopping_preference")

            with st.form("purchase_inputs", border=False):
                with st.container(gap="xsmall"):
                    st.markdown("**Chỉnh thông tin mua sắm**")
                    counts = st.columns(2)
                    spends = st.columns(2)
                    edits = {}
                    for column, (field, label, step) in zip((*counts, *spends), EDITABLE_FIELDS):
                        edits[field] = column.number_input(
                            label,
                            min_value=0,
                            value=int(profile[field]),
                            step=step,
                            key=f"{sample_label.lower()}_{field}",
                        )
                    st.caption("Mức chi dùng đơn vị gốc của dữ liệu.")
                    with st.expander("20 thông số hồ sơ", icon=":material/list_alt:"):
                        original_tab, edit_tab = st.tabs(["Giá trị gốc", "Chỉnh sửa"])
                        with original_tab:
                            st.table(
                                {label: format_profile_value(profile[field]) for field, label in PROFILE_FIELDS},
                                border="horizontal",
                                height=360,
                                alt="Hai mươi thông số gốc lấy từ hồ sơ mẫu đang chọn.",
                            )
                        with edit_tab:
                            st.caption("Các giá trị bắt đầu từ hồ sơ mẫu. Bấm Dự đoán để dùng toàn bộ chỉnh sửa.")
                            with st.container(height=360, border=False):
                                with st.grid(2, min_column_width=240):
                                    for field, label in PROFILE_FIELDS:
                                        value = profile_input(
                                            field, label, profile[field], key=f"{sample_label.lower()}_{field}"
                                        )
                                        if value is not None:
                                            edits[field] = value
                    predict_column, reset_column = st.columns([1.3, 1], gap="small")
                    submitted = predict_column.form_submit_button(
                        "Dự đoán", type="primary", icon=":material/play_arrow:", width="stretch", key="predict"
                    )
                    reset_column.form_submit_button(
                        "Về giá trị gốc",
                        icon=":material/restart_alt:",
                        width="stretch",
                        key="reset_profile",
                        on_click=reset_profile,
                        args=(sample_label, profile),
                    )

        if submitted:
            profiles = [profile]
            if any(value != profile[field] for field, value in edits.items()):
                profiles.append({**profile, **edits})
            prepared = add_features(pd.DataFrame(profiles))
            feature_order = metadata["scenarios"]["D"]["feature_order"]
            predictions = [
                metadata["id_to_label"][str(int(prediction_id))]
                for prediction_id in pipeline.predict(prepared.loc[:, feature_order])
            ]
            st.session_state["submitted_prediction"] = (predictions, prepared)

        result = st.session_state["submitted_prediction"]
        with result_column:
            st.header("Kết quả dự đoán", icon=":material/insights:")
            st.markdown(f"**Nhãn hồ sơ mẫu trong dữ liệu** · {label_in_data}")
            if result is None:
                st.info("Bấm **Dự đoán** để xem nhãn mô hình và sáu đặc trưng tự tạo.", icon=":material/info:")
            else:
                predictions, _ = result
                if len(predictions) == 2:
                    st.markdown("**Nhãn mô hình dự đoán**")
                    with st.grid(2, min_column_width=140, gap="small"):
                        st.metric("Đầu vào gốc", predictions[0], border=True)
                        st.metric("Đầu vào đã chỉnh", predictions[1], border=True)
                else:
                    st.metric("Nhãn mô hình dự đoán", predictions[0], border=True)
                st.markdown(CLASS_DESCRIPTIONS[predictions[-1]])
                st.caption("Kết quả theo lần bấm Dự đoán gần nhất.")

        if result is not None:
            _, prepared = result
            current = format_features(prepared.iloc[-1])
            st.header("Sáu đặc trưng tự tạo", icon=":material/functions:")
            if len(prepared) == 2:
                original = format_features(prepared.iloc[0])
                comparison = {
                    "Đặc trưng": [label for _, label, _ in FEATURE_DETAILS],
                    "Đầu vào gốc": [original[field] for field, _, _ in FEATURE_DETAILS],
                    "Đầu vào đã chỉnh": [
                        f"**{current[field]}**" if current[field] != original[field] else current[field]
                        for field, _, _ in FEATURE_DETAILS
                    ],
                }
                st.table(
                    comparison, hide_index=True, border="horizontal",
                    alt="So sánh sáu đặc trưng tính từ đầu vào gốc và đầu vào đã chỉnh của cùng một hồ sơ.",
                )
                if all(prepared.iloc[0][field] == prepared.iloc[1][field] for field, _, _ in EDITABLE_FIELDS):
                    st.caption("Sáu đặc trưng này được tính từ bốn thông số mua sắm.")
                with st.expander("Cách đọc các đặc trưng"):
                    for field, label, description in FEATURE_DETAILS:
                        st.markdown(f"**{label}** (`{field}`) · {description}")
            else:
                with st.grid(3, min_column_width=240):
                    for field, label, description in FEATURE_DETAILS:
                        st.metric(label, current[field], help=f"`{field}` · {description}", border=True)

        st.header("Điểm trên tập kiểm thử", icon=":material/analytics:")
        st.caption("Kịch bản D · 24 thuộc tính gốc + 6 đặc trưng tự tạo · SVM tuyến tính, C = 1, trọng số lớp mặc định")
        with st.grid(3, min_column_width=210):
            st.metric("Độ chính xác (Accuracy)", f"{vi_number(test_scores['accuracy'] * 100, 2)}%", border=True)
            st.metric("Macro F1", vi_number(test_scores["macro_f1"], 4), border=True)
            st.metric("F1 của lớp Hybrid", vi_number(test_scores["hybrid_f1"], 4), border=True)
