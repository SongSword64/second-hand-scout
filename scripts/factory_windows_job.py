"""Windows process containment for a worker held at a stdin startup gate."""
import ctypes
from ctypes import wintypes
import time


class BasicLimits(ctypes.Structure):
    _fields_ = [
        ("process_time", ctypes.c_int64), ("job_time", ctypes.c_int64),
        ("flags", wintypes.DWORD), ("min_working_set", ctypes.c_size_t),
        ("max_working_set", ctypes.c_size_t), ("max_processes", wintypes.DWORD),
        ("affinity", ctypes.c_size_t), ("priority", wintypes.DWORD),
        ("scheduling", wintypes.DWORD),
    ]


class ExtendedLimits(ctypes.Structure):
    _fields_ = [
        ("basic", BasicLimits), ("io", ctypes.c_uint64 * 6),
        ("process_memory", ctypes.c_size_t), ("job_memory", ctypes.c_size_t),
        ("peak_process_memory", ctypes.c_size_t), ("peak_job_memory", ctypes.c_size_t),
    ]


class Accounting(ctypes.Structure):
    _fields_ = [
        ("times", ctypes.c_int64 * 4), ("faults", wintypes.DWORD),
        ("total", wintypes.DWORD), ("active", wintypes.DWORD), ("terminated", wintypes.DWORD),
    ]


class Job:
    def __init__(self, child):
        api = ctypes.WinDLL("kernel32", use_last_error=True)
        handle, dword, pointer = wintypes.HANDLE, wintypes.DWORD, ctypes.c_void_p
        self.close = api.CloseHandle
        self.close.argtypes = [handle]
        self.terminate = api.TerminateJobObject
        self.terminate.argtypes = [handle, wintypes.UINT]
        self.query = api.QueryInformationJobObject
        self.query.argtypes = [handle, ctypes.c_int, pointer, dword, pointer]
        create = api.CreateJobObjectW
        create.argtypes = [pointer, wintypes.LPCWSTR]
        create.restype = handle
        configure = api.SetInformationJobObject
        configure.argtypes = [handle, ctypes.c_int, pointer, dword]
        open_process = api.OpenProcess
        open_process.argtypes = [dword, wintypes.BOOL, dword]
        open_process.restype = handle
        assign = api.AssignProcessToJobObject
        assign.argtypes = [handle, handle]
        self.handle = self.check(create(None, None))
        try:
            limits = ExtendedLimits()
            limits.basic.flags = 0x2000  # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
            self.check(configure(self.handle, 9, ctypes.byref(limits), ctypes.sizeof(limits)))
            process = self.check(open_process(0x0101, False, child.pid))
            try:
                self.check(assign(self.handle, process))
            finally:
                self.close(process)
        except BaseException:
            self.close(self.handle)
            raise

    @staticmethod
    def check(result):
        if not result:
            raise ctypes.WinError(ctypes.get_last_error())
        return result

    def stop(self):
        try:
            self.check(self.terminate(self.handle, 1))
            deadline = time.monotonic() + 5
            counts = Accounting()
            while True:
                self.check(self.query(self.handle, 1, ctypes.byref(counts), ctypes.sizeof(counts), None))
                if counts.active == 0:
                    return
                if time.monotonic() >= deadline:
                    raise TimeoutError("job still contains an active process")
                time.sleep(0.05)
        finally:
            self.close(self.handle)
