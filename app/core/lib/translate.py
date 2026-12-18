from contextvars import ContextVar, Token
from typing import Optional

# Language codes accepted from clients, mapped to the index used in
# the `translations` lists below: [english, khmer, chinese].
SUPPORTED_LANGUAGES = {
    # The platform's numeric language codes: 1 English, 2 Khmer, 3 Chinese.
    "1": 0,
    "2": 1,
    "3": 2,
    "en": 0,
    "kh": 1,
    "km": 1,  # ISO 639-1 code for Khmer (Accept-Language sends this)
    "zh": 2,
    "cn": 2,
}
DEFAULT_LANGUAGE = "en"

_language_index: ContextVar[int] = ContextVar(
    "_language_index",
    default=SUPPORTED_LANGUAGES[DEFAULT_LANGUAGE],
)


def set_lang(index: int) -> Token[int]:
    return _language_index.set(index)


def reset_lang(token: Token[int]) -> None:
    _language_index.reset(token)


def get_lang() -> int:
    return _language_index.get()


def resolve_lang(code: Optional[str]) -> int:
    """Map a client language code ('en', 'kh', 'km', 'zh', ...) to a translation
    index, falling back to the default language for unknown/missing codes.
    Accepts raw Accept-Language values like 'km-KH,km;q=0.9'."""
    if not code:
        return SUPPORTED_LANGUAGES[DEFAULT_LANGUAGE]
    primary = code.split(",")[0].split(";")[0].split("-")[0].strip().lower()
    return SUPPORTED_LANGUAGES.get(primary, SUPPORTED_LANGUAGES[DEFAULT_LANGUAGE])


translations: dict[str, list[str]] = {
    "success": [
        "Success",
        "ជោគជ័យ",
        "成功",
    ],
    "Success": [
        "Success",
        "ជោគជ័យ",
        "成功",
    ],
    # Work Schedules
    "Work schedules retrieved successfully.": [
        "Work schedules retrieved successfully.",
        "ទទួលបានកាលវិភាគការងារដោយជោគជ័យ។",
        "成功获取工作班次列表。",
    ],
    "Work schedule retrieved successfully.": [
        "Work schedule retrieved successfully.",
        "ទទួលបានកាលវិភាគការងារដោយជោគជ័យ។",
        "成功获取工作班次。",
    ],
    "Work schedule created successfully.": [
        "Work schedule created successfully.",
        "បង្កើតកាលវិភាគការងារដោយជោគជ័យ។",
        "成功创建工作班次。",
    ],
    "Work schedule updated successfully.": [
        "Work schedule updated successfully.",
        "ធ្វើបច្ចុប្បន្នភាពកាលវិភាគការងារដោយជោគជ័យ។",
        "成功更新工作班次。",
    ],
    "Work schedule deleted successfully.": [
        "Work schedule deleted successfully.",
        "លុបកាលវិភាគការងារដោយជោគជ័យ។",
        "成功删除工作班次。",
    ],
    # Employee Work Schedules
    "Employee work schedules retrieved successfully.": [
        "Employee work schedules retrieved successfully.",
        "ទទួលបានកាលវិភាគការងារបុគ្គលិកដោយជោគជ័យ។",
        "成功获取员工工作班次列表。",
    ],
    "Employee work schedule retrieved successfully.": [
        "Employee work schedule retrieved successfully.",
        "ទទួលបានកាលវិភាគការងារបុគ្គលិកដោយជោគជ័យ។",
        "成功获取员工工作班次。",
    ],
    "Employee work schedule assigned successfully.": [
        "Employee work schedule assigned successfully.",
        "កំណត់កាលវិភាគការងារបុគ្គលិកដោយជោគជ័យ។",
        "成功分配员工工作班次。",
    ],
    "Employee work schedule updated successfully.": [
        "Employee work schedule updated successfully.",
        "ធ្វើបច្ចុប្បន្នភាពកាលវិភាគការងារបុគ្គលិកដោយជោគជ័យ។",
        "成功更新员工工作班次。",
    ],
    "Employee work schedule deleted successfully.": [
        "Employee work schedule deleted successfully.",
        "លុបកាលវិភាគការងារបុគ្គលិកដោយជោគជ័យ។",
        "成功删除员工工作班次。",
    ],
    # Attendances
    "Attendances retrieved successfully.": [
        "Attendances retrieved successfully.",
        "ទទួលបានកំណត់ត្រាវត្តមានដោយជោគជ័យ។",
        "成功获取考勤记录列表。",
    ],
    "Attendance retrieved successfully.": [
        "Attendance retrieved successfully.",
        "ទទួលបានកំណត់ត្រាវត្តមានដោយជោគជ័យ។",
        "成功获取考勤记录。",
    ],
    "Checked in successfully.": [
        "Checked in successfully.",
        "ចុះវត្តមានចូលដោយជោគជ័យ។",
        "签到成功。",
    ],
    "Checked out successfully.": [
        "Checked out successfully.",
        "ចុះវត្តមានចេញដោយជោគជ័យ។",
        "签退成功。",
    ],
    "Attendance created successfully.": [
        "Attendance created successfully.",
        "បង្កើតកំណត់ត្រាវត្តមានដោយជោគជ័យ។",
        "成功创建考勤记录。",
    ],
    "Attendance updated successfully.": [
        "Attendance updated successfully.",
        "ធ្វើបច្ចុប្បន្នភាពកំណត់ត្រាវត្តមានដោយជោគជ័យ។",
        "成功更新考勤记录。",
    ],
    "Attendance deleted successfully.": [
        "Attendance deleted successfully.",
        "លុបកំណត់ត្រាវត្តមានដោយជោគជ័យ។",
        "成功删除考勤记录。",
    ],
    # Holidays
    "Holidays retrieved successfully.": [
        "Holidays retrieved successfully.",
        "ទទួលបានថ្ងៃឈប់សម្រាកដោយជោគជ័យ។",
        "成功获取节假日列表。",
    ],
    "Holiday retrieved successfully.": [
        "Holiday retrieved successfully.",
        "ទទួលបានថ្ងៃឈប់សម្រាកដោយជោគជ័យ។",
        "成功获取节假日。",
    ],
    "Holiday created successfully.": [
        "Holiday created successfully.",
        "បង្កើតថ្ងៃឈប់សម្រាកដោយជោគជ័យ។",
        "成功创建节假日。",
    ],
    "Holiday updated successfully.": [
        "Holiday updated successfully.",
        "ធ្វើបច្ចុប្បន្នភាពថ្ងៃឈប់សម្រាកដោយជោគជ័យ។",
        "成功更新节假日。",
    ],
    "Holiday deleted successfully.": [
        "Holiday deleted successfully.",
        "លុបថ្ងៃឈប់សម្រាកដោយជោគជ័យ។",
        "成功删除节假日。",
    ],
    # Events & Event Types
    "Events retrieved successfully.": [
        "Events retrieved successfully.",
        "ទទួលបានព្រឹត្តិការណ៍ដោយជោគជ័យ។",
        "成功获取活动列表。",
    ],
    "Event retrieved successfully.": [
        "Event retrieved successfully.",
        "ទទួលបានព្រឹត្តិការណ៍ដោយជោគជ័យ។",
        "成功获取活动。",
    ],
    "Event created successfully.": [
        "Event created successfully.",
        "បង្កើតព្រឹត្តិការណ៍ដោយជោគជ័យ។",
        "成功创建活动。",
    ],
    "Event updated successfully.": [
        "Event updated successfully.",
        "ធ្វើបច្ចុប្បន្នភាពព្រឹត្តិការណ៍ដោយជោគជ័យ។",
        "成功更新活动。",
    ],
    "Event deleted successfully.": [
        "Event deleted successfully.",
        "លុបព្រឹត្តិការណ៍ដោយជោគជ័យ។",
        "成功删除活动。",
    ],
    "Event types retrieved successfully.": [
        "Event types retrieved successfully.",
        "ទទួលបានប្រភេទព្រឹត្តិការណ៍ដោយជោគជ័យ។",
        "成功获取活动类型列表。",
    ],
    "Event type created successfully.": [
        "Event type created successfully.",
        "បង្កើតប្រភេទព្រឹត្តិការណ៍ដោយជោគជ័យ។",
        "成功创建活动类型。",
    ],
    # Leave Requests & Leave Types
    "Leave types retrieved successfully.": [
        "Leave types retrieved successfully.",
        "ទទួលបានប្រភេទការឈប់សម្រាកដោយជោគជ័យ។",
        "成功获取请假类型列表。",
    ],
    "Leave type retrieved successfully.": [
        "Leave type retrieved successfully.",
        "ទទួលបានប្រភេទការឈប់សម្រាកដោយជោគជ័យ។",
        "成功获取请假类型。",
    ],
    "Leave type created successfully.": [
        "Leave type created successfully.",
        "បង្កើតប្រភេទការឈប់សម្រាកដោយជោគជ័យ។",
        "成功创建请假类型。",
    ],
    "Leave type updated successfully.": [
        "Leave type updated successfully.",
        "ធ្វើបច្ចុប្បន្នភាពប្រភេទការឈប់សម្រាកដោយជោគជ័យ។",
        "成功更新请假类型。",
    ],
    "Leave type deleted successfully.": [
        "Leave type deleted successfully.",
        "លុបប្រភេទការឈប់សម្រាកដោយជោគជ័យ។",
        "成功删除请假类型。",
    ],
    "Leave requests retrieved successfully.": [
        "Leave requests retrieved successfully.",
        "ទទួលបានសំណើសុំឈប់សម្រាកដោយជោគជ័យ។",
        "成功获取请假申请列表。",
    ],
    "Leave request retrieved successfully.": [
        "Leave request retrieved successfully.",
        "ទទួលបានសំណើសុំឈប់សម្រាកដោយជោគជ័យ។",
        "成功获取请假申请。",
    ],
    "Leave request submitted successfully.": [
        "Leave request submitted successfully.",
        "ដាក់សំណើសុំឈប់សម្រាកដោយជោគជ័យ។",
        "请假申请提交成功。",
    ],
    "Leave request updated successfully.": [
        "Leave request updated successfully.",
        "ធ្វើបច្ចុប្បន្នភាពសំណើសុំឈប់សម្រាកដោយជោគជ័យ។",
        "成功更新请假申请。",
    ],
    "Leave request approved successfully.": [
        "Leave request approved successfully.",
        "អនុម័តសំណើសុំឈប់សម្រាកដោយជោគជ័យ។",
        "已批准请假申请。",
    ],
    "Leave request rejected successfully.": [
        "Leave request rejected successfully.",
        "បដិសេធសំណើសុំឈប់សម្រាកដោយជោគជ័យ។",
        "已拒绝请假申请。",
    ],
    "Leave request cancelled successfully.": [
        "Leave request cancelled successfully.",
        "បោះបង់សំណើសុំឈប់សម្រាកដោយជោគជ័យ។",
        "已取消请假申请。",
    ],
    "Leave request deleted successfully.": [
        "Leave request deleted successfully.",
        "លុបសំណើសុំឈប់សម្រាកដោយជោគជ័យ។",
        "成功删除请假申请。",
    ],
    # Check-in Locations
    "Check-in locations retrieved successfully.": [
        "Check-in locations retrieved successfully.",
        "ទទួលបានទីតាំងចុះវត្តមានដោយជោគជ័យ។",
        "成功获取打卡地点列表。",
    ],
    "Check-in location retrieved successfully.": [
        "Check-in location retrieved successfully.",
        "ទទួលបានទីតាំងចុះវត្តមានដោយជោគជ័យ។",
        "成功获取打卡地点。",
    ],
    "Check-in location created successfully.": [
        "Check-in location created successfully.",
        "បង្កើតទីតាំងចុះវត្តមានដោយជោគជ័យ។",
        "成功创建打卡地点。",
    ],
    "Check-in location updated successfully.": [
        "Check-in location updated successfully.",
        "ធ្វើបច្ចុប្បន្នភាពទីតាំងចុះវត្តមានដោយជោគជ័យ។",
        "成功更新打卡地点。",
    ],
    "Check-in location deleted successfully.": [
        "Check-in location deleted successfully.",
        "លុបទីតាំងចុះវត្តមានដោយជោគជ័យ។",
        "成功删除打卡地点。",
    ],
    # Attendance Settings
    "Attendance settings retrieved successfully.": [
        "Attendance settings retrieved successfully.",
        "ទទួលបានការកំណត់វត្តមានដោយជោគជ័យ។",
        "成功获取考勤设置列表。",
    ],
    "Effective attendance setting retrieved successfully.": [
        "Effective attendance setting retrieved successfully.",
        "ទទួលបានការកំណត់វត្តមានដែលកំពុងអនុវត្តដោយជោគជ័យ។",
        "成功获取生效的考勤设置。",
    ],
    "Attendance setting retrieved successfully.": [
        "Attendance setting retrieved successfully.",
        "ទទួលបានការកំណត់វត្តមានដោយជោគជ័យ។",
        "成功获取考勤设置。",
    ],
    "Attendance setting created successfully.": [
        "Attendance setting created successfully.",
        "បង្កើតការកំណត់វត្តមានដោយជោគជ័យ។",
        "成功创建考勤设置。",
    ],
    "Attendance setting updated successfully.": [
        "Attendance setting updated successfully.",
        "ធ្វើបច្ចុប្បន្នភាពការកំណត់វត្តមានដោយជោគជ័យ។",
        "成功更新考勤设置。",
    ],
    "Attendance setting deleted successfully.": [
        "Attendance setting deleted successfully.",
        "លុបការកំណត់វត្តមានដោយជោគជ័យ។",
        "成功删除考勤设置。",
    ],
    "Attendance setting not found.": [
        "Attendance setting not found.",
        "រកមិនឃើញការកំណត់វត្តមានទេ។",
        "未找到考勤设置。",
    ],
    "No active attendance setting configured.": [
        "No active attendance setting configured.",
        "មិនមានការកំណត់វត្តមានសកម្មត្រូវបានកំណត់ទេ។",
        "未配置有效的考勤设置。",
    ],
    "An attendance setting already exists for this scope.": [
        "An attendance setting already exists for this scope.",
        "ការកំណត់វត្តមានសម្រាប់វិសាលភាពនេះមានរួចហើយ។",
        "此范围已存在考勤设置。",
    ],
    "Default work schedule not found.": [
        "Default work schedule not found.",
        "រកមិនឃើញកាលវិភាគការងារលំនាំដើមទេ។",
        "未找到默认工作班次。",
    ],
    # Missing CRUD & validation messages across all attendance-service modules
    "My attendances retrieved successfully.": [
        "My attendances retrieved successfully.",
        "ទទួលបានកំណត់ត្រាវត្តមានរបស់ខ្ញុំដោយជោគជ័យ។",
        "成功获取我的考勤记录。",
    ],
    "Active employee work schedule retrieved successfully.": [
        "Active employee work schedule retrieved successfully.",
        "ទទួលបានកាលវិភាគការងារបុគ្គលិកសកម្មដោយជោគជ័យ។",
        "成功获取当前有效的员工工作班次。",
    ],
    "Holiday calendar retrieved successfully.": [
        "Holiday calendar retrieved successfully.",
        "ទទួលបានប្រតិទិនថ្ងៃឈប់សម្រាកដោយជោគជ័យ។",
        "成功获取节假日日历。",
    ],
    "Holiday calendars retrieved successfully.": [
        "Holiday calendars retrieved successfully.",
        "ទទួលបានប្រតិទិនថ្ងៃឈប់សម្រាកដោយជោគជ័យ។",
        "成功获取节假日日历列表。",
    ],
    "Holiday calendar created successfully.": [
        "Holiday calendar created successfully.",
        "បង្កើតប្រតិទិនថ្ងៃឈប់សម្រាកដោយជោគជ័យ។",
        "成功创建节假日日历。",
    ],
    "Holiday calendar updated successfully.": [
        "Holiday calendar updated successfully.",
        "ធ្វើបច្ចុប្បន្នភាពប្រតិទិនថ្ងៃឈប់សម្រាកដោយជោគជ័យ។",
        "成功更新节假日日历。",
    ],
    "Holiday calendar entry not found.": [
        "Holiday calendar entry not found.",
        "រកមិនឃើញធាតុប្រតិទិនថ្ងៃឈប់សម្រាកទេ។",
        "未找到节假日日历记录。",
    ],
    "A holiday already exists for this date.": [
        "A holiday already exists for this date.",
        "ថ្ងៃឈប់សម្រាកសម្រាប់កាលបរិច្ឆេទនេះមានរួចហើយ។",
        "该日期已存在节假日。",
    ],
    "Holiday found.": [
        "Holiday found.",
        "រកឃើញថ្ងៃឈប់សម្រាក។",
        "找到节假日。",
    ],
    "No holiday on this date.": [
        "No holiday on this date.",
        "មិនមានថ្ងៃឈប់សម្រាកនៅកាលបរិច្ឆេទនេះទេ។",
        "该日期无节假日。",
    ],
    "Event type retrieved successfully.": [
        "Event type retrieved successfully.",
        "ទទួលបានប្រភេទព្រឹត្តិការណ៍ដោយជោគជ័យ។",
        "成功获取活动类型。",
    ],
    "Event type updated successfully.": [
        "Event type updated successfully.",
        "ធ្វើបច្ចុប្បន្នភាពប្រភេទព្រឹត្តិការណ៍ដោយជោគជ័យ។",
        "成功更新活动类型。",
    ],
    "Event type deleted successfully.": [
        "Event type deleted successfully.",
        "លុបប្រភេទព្រឹត្តិការណ៍ដោយជោគជ័យ។",
        "成功删除活动类型。",
    ],
    "Event type not found.": [
        "Event type not found.",
        "រកមិនឃើញប្រភេទព្រឹត្តិការណ៍ទេ។",
        "未找到活动类型。",
    ],
    "Event type name already exists.": [
        "Event type name already exists.",
        "ឈ្មោះប្រភេទព្រឹត្តិការណ៍មានរួចហើយ។",
        "活动类型名称已存在。",
    ],
    "Event not found.": [
        "Event not found.",
        "រកមិនឃើញព្រឹត្តិការណ៍ទេ។",
        "未找到活动。",
    ],
    "Work schedule not found.": [
        "Work schedule not found.",
        "រកមិនឃើញកាលវិភាគការងារទេ។",
        "未找到工作班次。",
    ],
    "Work schedule name already exists.": [
        "Work schedule name already exists.",
        "ឈ្មោះកាលវិភាគការងារមានរួចហើយ។",
        "工作班次名称已存在。",
    ],
    "Employee work schedule not found.": [
        "Employee work schedule not found.",
        "រកមិនឃើញកាលវិភាគការងារបុគ្គលិកទេ។",
        "未找到员工工作班次。",
    ],
    "No active work schedule assignment found for this employee.": [
        "No active work schedule assignment found for this employee.",
        "រកមិនឃើញការកំណត់កាលវិភាគការងារសកម្មសម្រាប់បុគ្គលិកនេះទេ។",
        "未找到该员工的有效工作班次。",
    ],
    "Employee already has an active work schedule overlapping these dates.": [
        "Employee already has an active work schedule overlapping these dates.",
        "បុគ្គលិកមានកាលវិភាគការងារសកម្មត្រួតលើកាលបរិច្ឆេទទាំងនេះរួចហើយ។",
        "员工在这些日期已有重叠的有效工作班次。",
    ],
    "Attendance record not found.": [
        "Attendance record not found.",
        "រកមិនឃើញកំណត់ត្រាវត្តមានទេ។",
        "未找到考勤记录。",
    ],
    "Attendance record already exists for this employee and date.": [
        "Attendance record already exists for this employee and date.",
        "កំណត់ត្រាវត្តមានសម្រាប់បុគ្គលិក និងកាលបរិច្ឆេទនេះមានរួចហើយ។",
        "该员工在该日期已存在考勤记录。",
    ],
    "Employee has already checked in for this date.": [
        "Employee has already checked in for this date.",
        "បុគ្គលិកបានចុះវត្តមានចូលសម្រាប់កាលបរិច្ឆេទនេះរួចហើយ។",
        "员工今日已签到。",
    ],
    "Employee has already checked out for this date.": [
        "Employee has already checked out for this date.",
        "បុគ្គលិកបានចុះវត្តមានចេញសម្រាប់កាលបរិច្ឆេទនេះរួចហើយ។",
        "员工今日已签退。",
    ],
    "No check-in record found for this employee on this date.": [
        "No check-in record found for this employee on this date.",
        "រកមិនឃើញកំណត់ត្រាចុះវត្តមានចូលសម្រាប់បុគ្គលិកនេះនៅកាលបរិច្ឆេទនេះទេ។",
        "未找到该员工在该日期的签到记录。",
    ],
    "Check-in location not found.": [
        "Check-in location not found.",
        "រកមិនឃើញទីតាំងចុះវត្តមានទេ។",
        "未找到打卡地点。",
    ],
    "Check-in location name already exists.": [
        "Check-in location name already exists.",
        "ឈ្មោះទីតាំងចុះវត្តមានមានរួចហើយ។",
        "打卡地点名称已存在。",
    ],
    "Leave type not found.": [
        "Leave type not found.",
        "រកមិនឃើញប្រភេទការឈប់សម្រាកទេ។",
        "未找到请假类型。",
    ],
    "Leave type name already exists.": [
        "Leave type name already exists.",
        "ឈ្មោះប្រភេទការឈប់សម្រាកមានរួចហើយ។",
        "请假类型名称已存在。",
    ],
    "Selected leave type is inactive.": [
        "Selected leave type is inactive.",
        "ប្រភេទការឈប់សម្រាកដែលបានជ្រើសរើសមិនសកម្មទេ។",
        "所选请假类型未启用。",
    ],
    "Leave request not found.": [
        "Leave request not found.",
        "រកមិនឃើញសំណើសុំឈប់សម្រាកទេ។",
        "未找到请假申请。",
    ],
    "Attachment is required for this leave type.": [
        "Attachment is required for this leave type.",
        "ត្រូវការឯកសារភ្ជាប់សម្រាប់ប្រភេទការឈប់សម្រាកនេះ។",
        "此请假类型需要附件。",
    ],
    "Employee already has a pending or approved leave request for these dates.": [
        "Employee already has a pending or approved leave request for these dates.",
        "បុគ្គលិកមានសំណើសុំឈប់សម្រាកកំពុងរង់ចាំ ឬបានអនុម័តសម្រាប់កាលបរិច្ឆេទទាំងនេះរួចហើយ។",
        "员工在这些日期已有待审批或已批准的请假申请。",
    ],
    "Only pending leave requests can be updated.": [
        "Only pending leave requests can be updated.",
        "មានតែសំណើសុំឈប់សម្រាកដែលកំពុងរង់ចាំប៉ុណ្ណោះដែលអាចធ្វើបច្ចុប្បន្នភាពបាន។",
        "仅待审批的请假申请可更新。",
    ],
    "Only pending leave requests can be approved or rejected.": [
        "Only pending leave requests can be approved or rejected.",
        "មានតែសំណើសុំឈប់សម្រាកដែលកំពុងរង់ចាំប៉ុណ្ណោះដែលអាចអនុម័ត ឬបដិសេធបាន។",
        "仅待审批的请假申请可批准或拒绝。",
    ],
    "Only pending or approved leave requests can be cancelled.": [
        "Only pending or approved leave requests can be cancelled.",
        "មានតែសំណើសុំឈប់សម្រាកដែលកំពុងរង់ចាំ ឬបានអនុម័តប៉ុណ្ណោះដែលអាចបោះបង់បាន។",
        "仅待审批或已批准的请假申请可取消。",
    ],
    # Common validation & HTTP errors
    "An unexpected error occurred.": [
        "An unexpected error occurred.",
        "មានបញ្ហាមិនបានរំពឹងទុកកើតឡើង។",
        "发生意外错误。",
    ],
    "Bad request.": [
        "Bad request.",
        "សំណើមិនត្រឹមត្រូវ។",
        "错误的请求。",
    ],
    "Unauthorized.": [
        "Unauthorized.",
        "គ្មានសិទ្ធិចូលប្រើប្រាស់។",
        "未授权。",
    ],
    "Forbidden.": [
        "Forbidden.",
        "ត្រូវបានហាមឃាត់។",
        "禁止访问。",
    ],
    "Resource not found.": [
        "Resource not found.",
        "រកមិនឃើញធនធានទេ។",
        "未找到资源。",
    ],
    "Resource already exists.": [
        "Resource already exists.",
        "ធនធានមានរួចហើយ។",
        "资源已存在。",
    ],
    "check_out_at must be on or after check_in_at.": [
        "check_out_at must be on or after check_in_at.",
        "ម៉ោងចេញត្រូវតែស្មើ ឬក្រោយម៉ោងចូល។",
        "签退时间必须等于或晚于签到时间。",
    ],
    "effective_to must be on or after effective_from.": [
        "effective_to must be on or after effective_from.",
        "កាលបរិច្ឆេទបញ្ចប់ត្រូវតែស្មើ ឬក្រោយកាលបរិច្ឆេទចាប់ផ្តើម។",
        "结束日期必须等于或晚于开始日期。",
    ],
    "end_at must be on or after start_at.": [
        "end_at must be on or after start_at.",
        "ពេលវេលាបញ្ចប់ត្រូវតែស្មើ ឬក្រោយពេលវេលាចាប់ផ្តើម។",
        "结束时间必须等于或晚于开始时间。",
    ],
    "end_date must be on or after start_date.": [
        "end_date must be on or after start_date.",
        "កាលបរិច្ឆេទបញ្ចប់ត្រូវតែស្មើ ឬក្រោយកាលបរិច្ឆេទចាប់ផ្តើម។",
        "结束日期必须等于或晚于开始日期。",
    ],
    "Half-day leave must have start_date equal to end_date.": [
        "Half-day leave must have start_date equal to end_date.",
        "ការឈប់សម្រាកកន្លះថ្ងៃត្រូវតែមានថ្ងៃចាប់ផ្តើមស្មើនឹងថ្ងៃបញ្ចប់។",
        "半天假开始日期必须等于结束日期。",
    ],
    "half_day_period is required for half-day leave.": [
        "half_day_period is required for half-day leave.",
        "ត្រូវការពេលវេលា (ព្រឹក/រសៀល) សម្រាប់ការឈប់សម្រាកកន្លះថ្ងៃ។",
        "半天假必须指定上午或下午。",
    ],
    "auto_check_out_time is required when auto_check_out_enabled is True.": [
        "auto_check_out_time is required when auto_check_out_enabled is True.",
        "ត្រូវការម៉ោងចេញដោយស្វ័យប្រវត្តិ នៅពេលបើកមុខងារចេញស្វ័យប្រវត្តិ។",
        "启用自动签退时必须设置自动签退时间。",
    ],
    "require_gps must be True when enforce_geofence is enabled.": [
        "require_gps must be True when enforce_geofence is enabled.",
        "ត្រូវតែបើកការទាមទារ GPS នៅពេលបើកការកំណត់ព្រំដែនទីតាំង។",
        "启用地理围栏时必须启用 GPS 要求。",
    ],
    # Overtime Requests
    "Overtime requests retrieved successfully.": [
        "Overtime requests retrieved successfully.",
        "ទទួលបានសំណើថែមម៉ោងដោយជោគជ័យ។",
        "成功获取加班申请列表。",
    ],
    "Overtime request retrieved successfully.": [
        "Overtime request retrieved successfully.",
        "ទទួលបានសំណើថែមម៉ោងដោយជោគជ័យ។",
        "成功获取加班申请。",
    ],
    "Overtime request submitted successfully.": [
        "Overtime request submitted successfully.",
        "ដាក់សំណើថែមម៉ោងដោយជោគជ័យ។",
        "加班申请提交成功。",
    ],
    "Overtime request updated successfully.": [
        "Overtime request updated successfully.",
        "ធ្វើបច្ចុប្បន្នភាពសំណើថែមម៉ោងដោយជោគជ័យ។",
        "成功更新加班申请。",
    ],
    "Overtime request approved successfully.": [
        "Overtime request approved successfully.",
        "អនុម័តសំណើថែមម៉ោងដោយជោគជ័យ។",
        "已批准加班申请。",
    ],
    "Overtime request rejected successfully.": [
        "Overtime request rejected successfully.",
        "បដិសេធសំណើថែមម៉ោងដោយជោគជ័យ។",
        "已拒绝加班申请。",
    ],
    "Overtime request cancelled successfully.": [
        "Overtime request cancelled successfully.",
        "បោះបង់សំណើថែមម៉ោងដោយជោគជ័យ។",
        "已取消加班申请。",
    ],
    "Overtime request deleted successfully.": [
        "Overtime request deleted successfully.",
        "លុបសំណើថែមម៉ោងដោយជោគជ័យ។",
        "成功删除加班申请。",
    ],
    "Overtime request not found.": [
        "Overtime request not found.",
        "រកមិនឃើញសំណើថែមម៉ោងទេ។",
        "未找到加班申请。",
    ],
    "Employee already has a pending or approved overtime request for this time range.": [
        "Employee already has a pending or approved overtime request for this time range.",
        "បុគ្គលិកមានសំណើថែមម៉ោងកំពុងរង់ចាំ ឬបានអនុម័តសម្រាប់ចន្លោះម៉ោងនេះរួចហើយ។",
        "员工在该时间段已有待审批或已批准的加班申请。",
    ],
    "Only pending overtime requests can be updated.": [
        "Only pending overtime requests can be updated.",
        "មានតែសំណើថែមម៉ោងដែលកំពុងរង់ចាំប៉ុណ្ណោះដែលអាចធ្វើបច្ចុប្បន្នភាពបាន។",
        "仅待审批的加班申请可更新。",
    ],
    "Only pending overtime requests can be approved or rejected.": [
        "Only pending overtime requests can be approved or rejected.",
        "មានតែសំណើថែមម៉ោងដែលកំពុងរង់ចាំប៉ុណ្ណោះដែលអាចអនុម័ត ឬបដិសេធបាន។",
        "仅待审批的加班申请可批准或拒绝。",
    ],
    "Only pending or approved overtime requests can be cancelled.": [
        "Only pending or approved overtime requests can be cancelled.",
        "មានតែសំណើថែមម៉ោងដែលកំពុងរង់ចាំ ឬបានអនុម័តប៉ុណ្ណោះដែលអាចបោះបង់បាន។",
        "仅待审批或已批准的加班申请可取消。",
    ],
    "end_time must be after start_time.": [
        "end_time must be after start_time.",
        "ម៉ោងបញ្ចប់ត្រូវតែក្រោយម៉ោងចាប់ផ្តើម។",
        "结束时间必须晚于开始时间。",
    ],
}


def get_translation(key: str) -> str:
    """Return translation for `key` in the active language, falling back to English or key."""
    entry = translations.get(key)
    if not entry:
        return key
    index = get_lang()
    return entry[index] if index < len(entry) else entry[0]


def translate_message(message: str) -> str:
    """Translate a response message if present in `translations`, else return unchanged."""
    return get_translation(message)
