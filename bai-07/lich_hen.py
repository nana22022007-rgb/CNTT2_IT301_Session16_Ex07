"""Lịch hẹn khám trong ngày của Vinmec: hai giải pháp cùng giao diện, đổi giải pháp giữa chừng, đo so sánh."""
import random
import timeit


def check_code(code):
    """Có sẵn. Mã hẹn dạng VM và 4 chữ số; trả mã viết hoa."""
    c = code.strip().upper()
    if len(c) != 6 or c[:2] != "VM" or not c[2:].isdigit():
        raise ValueError("Mã hẹn phải có dạng VM và 4 chữ số")
    return c


def check_time(text):
    """Có sẵn. Giờ khám HH:MM từ 07:00 đến 17:00."""
    t = text.strip()
    if not (len(t) == 5 and t[2] == ":" and t[:2].isdigit() and t[3:].isdigit()) or int(t[3:]) > 59 \
            or not "07:00" <= t <= "17:00":
        raise ValueError("Giờ khám phải có dạng HH:MM từ 07:00 đến 17:00")
    return t


class ScheduleV1:
    """Giải pháp 1: thêm vào cuối rồi xếp lại cả lịch. Lỗi: mã sai, mã trùng ("Mã hẹn đã có: <mã>"), giờ sai, lịch trống ("Không còn lịch hẹn")."""

    def __init__(self, items=()):
        # Lưu danh sách cặp (giờ, mã) theo thứ tự khám và tập mã đã dùng để kiểm tra trùng O(1).
        self._items = list(items)
        self._codes = {code for _, code in self._items}

    def _validate_entry(self, code, time_text):
        """Kiểm tra mã hẹn, trùng mã và giờ khám; trả về cặp (giờ, mã) hợp lệ."""
        normalized_code = check_code(code)
        if normalized_code in self._codes:
            raise ValueError(f"Mã hẹn đã có: {normalized_code}")
        valid_time = check_time(time_text)
        return (valid_time, normalized_code)

    def add(self, code, time_text):
        """Thêm lịch hẹn; trả vị trí (đếm từ 1) của lịch hẹn trong lịch đã xếp."""
        entry = self._validate_entry(code, time_text)
        self._items.append(entry)
        self._codes.add(entry[1])

        # Xếp lại toàn bộ lịch bằng Selection sort (không dùng hàm xếp có sẵn).
        total = len(self._items)
        for i in range(total - 1):
            min_idx = i
            for j in range(i + 1, total):
                if self._items[j] < self._items[min_idx]:
                    min_idx = j
            if min_idx != i:
                self._items[i], self._items[min_idx] = self._items[min_idx], self._items[i]

        return self._items.index(entry) + 1

    def pop_next(self):
        """Lấy ra lịch hẹn sớm nhất; trả (giờ, mã)."""
        if not self._items:
            raise ValueError("Không còn lịch hẹn")
        earliest = self._items.pop(0)
        self._codes.discard(earliest[1])
        return earliest

    def snapshot(self):
        """List (giờ, mã) theo thứ tự khám (bản chép)."""
        return list(self._items)


class ScheduleV2(ScheduleV1):
    """Giải pháp 2: cùng giao diện ScheduleV1, nhưng không được xếp lại cả lịch ở mỗi lần thêm."""

    def add(self, code, time_text):
        """Thêm lịch hẹn; trả vị trí (đếm từ 1) của lịch hẹn trong lịch đã xếp."""
        entry = self._validate_entry(code, time_text)

        # Tìm vị trí chèn bằng tìm kiếm nhị phân trên danh sách đã xếp tăng dần.
        low = 0
        high = len(self._items)
        while low < high:
            mid = (low + high) // 2
            if self._items[mid] < entry:
                low = mid + 1
            else:
                high = mid

        self._items.insert(low, entry)
        self._codes.add(entry[1])
        return low + 1


def switch(schedule, which):
    """Tạo lịch của giải pháp which ("1" hoặc "2") với đúng dữ liệu hiện có."""
    option = str(which).strip()
    if option == "1":
        return ScheduleV1(schedule.snapshot())
    if option == "2":
        return ScheduleV2(schedule.snapshot())
    raise ValueError("Giải pháp phải là 1 hoặc 2")


def make_schedule(kind=ScheduleV2):
    """Có sẵn. Lịch mẫu 4 lịch hẹn."""
    s = kind()
    for code, time in (("VM1001", "08:30"), ("VM1002", "07:45"), ("VM1003", "10:15"), ("VM1004", "08:30")):
        s.add(code, time)
    return s


def benchmark(sizes=(100, 200, 400)):
    """Mỗi n một dòng (n, ms giải pháp 1, ms giải pháp 2): thêm n lịch hẹn ngẫu nhiên (hạt giống 7)."""
    rows = []
    for size in sizes:
        rng = random.Random(7)
        sample_entries = [
            (f"VM{index:04d}", f"{rng.randint(7, 16):02d}:{rng.randint(0, 59):02d}")
            for index in range(size)
        ]

        def run_v1():
            sched = ScheduleV1()
            for code, time_text in sample_entries:
                sched.add(code, time_text)

        def run_v2():
            sched = ScheduleV2()
            for code, time_text in sample_entries:
                sched.add(code, time_text)

        v1_ms = timeit.timeit(run_v1, number=1) * 1000
        v2_ms = timeit.timeit(run_v2, number=1) * 1000
        rows.append((size, v1_ms, v2_ms))
    return rows
