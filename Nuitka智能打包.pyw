import sys
import os
import subprocess
import shutil
import re
import ast
import zipfile
import hashlib
import time
import winreg
import threading
import concurrent.futures
import json
import socket
import psutil
from glob import glob
from queue import Queue, Empty
from PyQt5.QtWidgets import (QApplication, QMainWindow, QLabel, QTextEdit, 
                             QVBoxLayout, QHBoxLayout, QWidget, QMessageBox, 
                             QPushButton, QFileDialog, QCheckBox, QListWidget, 
                             QLineEdit, QProgressBar, QGridLayout, QGroupBox, QTabWidget)
from PyQt5.QtCore import Qt, pyqtSignal, QObject, QThread, QSettings, QRect
from PyQt5.QtGui import QFont, QIcon
MODULE_TO_PACKAGE = {
    'cv2': 'opencv-python',
    'PIL': 'Pillow',
    'sklearn': 'scikit-learn',
    'skimage': 'scikit-image',
    'yaml': 'PyYAML',
    'bs4': 'beautifulsoup4',
    'wx': 'wxPython',
    'serial': 'pyserial',
    'usb': 'pyusb',
    'git': 'GitPython',
    'dateutil': 'python-dateutil',
    'dotenv': 'python-dotenv',
    'cv': 'opencv-python',
    'Image': 'Pillow',
    'Crypto': 'pycryptodome',
    'OpenGL': 'PyOpenGL',
    'socks': 'PySocks',
    'Bio': 'biopython',
    'docx': 'python-docx',
    'pptx': 'python-pptx',
    'flask': 'Flask',
    'django': 'Django',
    'jwt': 'PyJWT',
    'jose': 'python-jose',
    'psycopg2': 'psycopg2-binary',
    'pymysql': 'PyMySQL',
    'sqlalchemy': 'SQLAlchemy',
    'apscheduler': 'APScheduler',
    'barcode': 'python-barcode',
    'fitz': 'PyMuPDF',
    'speech_recognition': 'SpeechRecognition',
    'gtts': 'gTTS',
    'zmq': 'pyzmq',
    'grpc': 'grpcio',
    'google': 'google-api-python-client',
    'win32api': 'pywin32',
    'win32gui': 'pywin32',
    'win32con': 'pywin32',
    'win32process': 'pywin32',
    'win32event': 'pywin32',
    'win32file': 'pywin32',
    'win32pipe': 'pywin32',
    'win32security': 'pywin32',
    'win32com': 'pywin32',
    'pywintypes': 'pywin32',
    'pythoncom': 'pywin32',
    'wmi': 'WMI',
    'tkinterdnd2': 'tkinterdnd2-universal',
}
MODULE_TO_PLUGIN = {
    'pyside6': 'pyside6',
    'pyside2': 'pyside2',
    'pyqt6': 'pyqt6',
    'pyqt5': 'pyqt5',
    'tkinter': 'tk-inter',
    'tkinterdnd2': 'tk-inter',
    'customtkinter': 'tk-inter',
    'ttkbootstrap': 'tk-inter',
    'kivy': 'kivy',
    'eventlet': 'eventlet',
    'multiprocessing': 'multiprocessing',
    'playwright': 'playwright',
}
FALLBACK_NUITKA_PLUGINS = {
    'anti-bloat', 'data-files', 'delvewheel', 'dill-compat', 'dll-files',
    'eventlet', 'gevent', 'gi', 'glfw', 'kivy', 'matplotlib',
    'multiprocessing', 'no-qt', 'options-nanny', 'pbr-compat',
    'pkg-resources', 'playwright', 'pmw-freezer', 'pylint-warnings',
    'pyqt5', 'pyqt6', 'pyside2', 'pyside6', 'pywebview', 'spacy',
    'tk-inter', 'transformers', 'upx'
}
PACKAGES_NEEDING_DATA = [
    'pypinyin', 'jieba', 'certifi', 'httpx', 'requests', 'google',
    'customtkinter', 'tkinterdnd2',
    'nltk', 'spacy', 'paddleocr', 'easyocr',
    'face_recognition_models', 'reportlab',
    'playwright',
]
STDLIB_MODULES = {
    '__future__', '_thread', 'abc', 'argparse', 'array', 'ast', 'asyncio',
    'encodings',
    'atexit', 'base64', 'bisect', 'builtins', 'bz2', 'cProfile', 'cmath',
    'cmd', 'code', 'codecs', 'codeop', 'collections', 'compileall',
    'concurrent', 'configparser', 'contextlib', 'contextvars', 'copy',
    'csv', 'ctypes', 'curses', 'dataclasses', 'datetime', 'dbm', 'decimal',
    'difflib', 'dis', 'distutils', 'doctest', 'email', 'enum', 'faulthandler',
    'filecmp', 'fileinput', 'fnmatch', 'fractions', 'functools', 'gc',
    'getopt', 'getpass', 'gettext', 'glob', 'gzip', 'hashlib', 'heapq', 'hmac',
    'html', 'http', 'idlelib', 'importlib', 'inspect', 'io', 'ipaddress',
    'itertools', 'json', 'keyword', 'linecache', 'locale', 'logging', 'lzma',
    'math', 'mimetypes', 'mmap', 'msvcrt', 'multiprocessing', 'netrc',
    'nt', 'numbers', 'operator', 'os', 'pathlib', 'pickle', 'pkgutil',
    'platform', 'pprint', 'profile', 'pydoc', 'queue', 'random', 're',
    'secrets', 'selectors', 'shelve', 'shlex', 'shutil', 'signal', 'socket',
    'sqlite3', 'ssl', 'stat', 'statistics', 'string', 'struct', 'subprocess',
    'symtable', 'sys', 'tarfile', 'tempfile', 'textwrap', 'threading', 'time',
    'timeit', 'tkinter', 'token', 'tokenize', 'trace', 'traceback', 'turtle',
    'types', 'typing', 'unittest', 'urllib', 'uuid', 'warnings', 'weakref',
    'winreg', 'xml', 'zipfile', 'zlib',
    'webbrowser',
    'winsound'
}
RUNTIME_STDLIB_MODULES = getattr(sys, 'stdlib_module_names', set())
if RUNTIME_STDLIB_MODULES:
    STDLIB_MODULES.update(RUNTIME_STDLIB_MODULES)
SKIP_INSTALL_MODULES = {
    '_typeshed', 'java', 'pyodide', 'astroid', 'ipykernel', 'yapf',
    'numpy_distutils', 'numba', 'pyarrow', 'odf', 'h2', 'OpenSSL',
    'winreg', 'msvcrt', 'nt', 'posix', '_posixsubprocess',
    'org', 'jnius', 'android', 'objc', 'Foundation', 'AppKit',
    'pkg_resources', 'setuptools', 'distutils', 'easy_install',
    'IPython', 'jupyter', 'notebook', 'pytest', 'nose', 'mock',
    'sphinx', 'docutils', 'pygments', 'jedi', 'parso', 'black',
    'mypy', 'pylint', 'flake8', 'pyflakes', 'pep8', 'autopep8',
    'isort', 'bandit', 'coverage', 'tox', 'virtualenv', 'pipenv',
    'poetry', 'flit', 'twine', 'wheel', 'build', 'installer',
    '_frozen_importlib', '_frozen_importlib_external', '_imp', '_abc',
    '_warnings', '_io', '_signal', '_weakref', '_thread', '_locale',
    '_stat', '_collections_abc', '_sitebuiltins', '_bootlocale',
    '_virtualenv', '_distutils_hack', 'antigravity', 'this',
    'idlelib', 'lib2to3', 'ensurepip', 'venv', 'pydoc', 'pydoc_data',
    'test', 'tests', 'testing', '_pytest', 'conftest',
    'cython', 'Cython', 'pyximport', 'mypyc', 'typed_ast',
    'cffi', 'ffi', '_cffi_backend',
    'readline', 'rlcompleter', 'pyreadline', 'pyreadline3',
    'numpy.distutils', 'numpy.f2py', 'numpy.testing',
    'pandas.testing', 'pandas._testing',
    'torch.testing', 'tensorflow.python.platform',
    'jax', 'flax', 'optax', 'chex', 'debugpy',
    'pyqt5_tools', 'qt5_tools', 'pyqt6_tools',
    'PyQt5.uic', 'PyQt6.uic', 'PySide2.scripts', 'PySide6.scripts',
}
GUI_FRAMEWORKS = {'pyqt5', 'pyqt6', 'pyside2', 'pyside6', 'tkinter', 'tkinterdnd2', 'ttkbootstrap', 'customtkinter', 'wx', 'kivy', 'pygame'}
PYQT5_WIDGETS_TRIM_DLLS = [
    'PyQt5/qt-plugins/platforms/qminimal.dll',
    'PyQt5/qt-plugins/platforms/qoffscreen.dll',
    'PyQt5/qt-plugins/platforms/qwebgl.dll',
    'qt5quick.dll',
    'qt5qml.dll',
    'qt5qmlmodels.dll',
    'qt5multimedia.dll',
    'qt5websockets.dll',
    'qt5network.dll',
    'libeay32.dll',
    'ssleay32.dll',
    'qt5dbus.dll',
    'qt5svg.dll',
    'qt5printsupport.dll',
    'PyQt5/qt-plugins/styles/qwindowsvistastyle.dll',
    'PyQt5/qt-plugins/platformthemes/qxdgdesktopportal.dll',
    'PyQt5/qt-plugins/printsupport/windowsprintersupport.dll',
    'PyQt5/qt-plugins/imageformats/qsvg.dll',
    'PyQt5/qt-plugins/iconengines/qsvgicon.dll',
    'PyQt5/qt-plugins/imageformats/qgif.dll',
    'PyQt5/qt-plugins/imageformats/qicns.dll',
    'PyQt5/qt-plugins/imageformats/qjpeg.dll',
    'PyQt5/qt-plugins/imageformats/qtga.dll',
    'PyQt5/qt-plugins/imageformats/qtiff.dll',
    'PyQt5/qt-plugins/imageformats/qwbmp.dll',
    'PyQt5/qt-plugins/imageformats/qwebp.dll',
]
QT_TRIM_ALLOWED_PYQT5_IMPORTS = {
    'PyQt5',
    'PyQt5.QtCore',
    'PyQt5.QtGui',
    'PyQt5.QtWidgets',
    'PyQt5.sip',
}
QT_TRIM_BLOCKED_BINDINGS = ('PyQt6', 'PySide2', 'PySide6')
QT_TRIM_BLOCKED_SYMBOLS = (
    'QtSvg', 'QtMultimedia', 'QtNetwork', 'QtWebSockets', 'QtPrintSupport',
    'QtQuick', 'QtQml', 'QtDBus', 'QtWebEngine', 'QtWebEngineWidgets',
    'QSvgWidget', 'QSvgRenderer', 'QSvgGenerator',
    'QMediaPlayer', 'QAudioOutput', 'QSound',
    'QWebEngineView', 'QQuickView', 'QQuickWidget', 'QQmlApplicationEngine',
    'QPrinter', 'QPrintDialog', 'QPrintPreviewDialog', 'QPrintPreviewWidget',
    'QNetworkAccessManager', 'QTcpSocket', 'QUdpSocket', 'QLocalSocket',
)
QT_TRIM_RISKY_RESOURCE_EXTS = {
    '.svg', '.jpg', '.jpeg', '.gif', '.webp', '.tga', '.tif', '.tiff', '.wbmp', '.icns'
}
QT_TRIM_SCAN_SKIP_DIRS = {
    'venv', '.venv', '__pycache__', '.git', 'node_modules', '.idea', '.vscode',
    'build', 'dist', 'test', 'tests'
}
EXCLUDE_FROM_BUILD = [
    'pip', 'wheel', 'ensurepip', 'venv',
    'IPython', 'jupyter', 'notebook',
    'sphinx', 'docutils', 'pylint',
    'idlelib', 'turtledemo',
    'antigravity', 'this',
]
HIDDEN_IMPORTS = [
    'secrets',
    'encodings.idna',
    'multiprocessing.popen_spawn_win32',
]
MIN_DISK_SPACE_MB = 500
DEPENDENCY_CONFLICTS = {
    'numpy': {
        'pandas<1.0': 'numpy>=1.16',
        'pandas>=1.0,<1.3': 'numpy>=1.16,<1.22',
        'pandas>=1.3': 'numpy>=1.20',
    },
    'tensorflow': {
        'numpy>=1.24': '不兼容，tensorflow需要numpy<1.24',
    },
    'torch': {
        'numpy>=1.24': '不兼容，torch需要numpy<1.24',
    }
}
PYPI_MIRRORS = [
    {'url': 'https://mirrors.aliyun.com/pypi/simple/', 'name': '阿里源', 'host': 'mirrors.aliyun.com'},
    {'url': 'https://pypi.mirrors.ustc.edu.cn/simple/', 'name': '中科大源', 'host': 'pypi.mirrors.ustc.edu.cn'},
]
ERROR_DIAGNOSTICS = {
    'LINK : fatal error LNK1104': {
        'reason': '链接器错误：无法打开文件',
        'solutions': [
            '1. 检查是否有杀毒软件拦截',
            '2. 关闭其他占用文件的程序',
            '3. 以管理员身份运行',
            '4. 检查磁盘空间是否充足'
        ]
    },
    'error: Microsoft Visual C++': {
        'reason': '缺少MSVC编译器',
        'solutions': [
            '1. 确保已正确配置MinGW（检查plugins目录）',
            '2. 或安装Microsoft Visual C++ Build Tools',
            '3. 重启程序让Nuitka自动下载编译器'
        ]
    },
    'FileNotFoundError': {
        'reason': '文件路径问题',
        'solutions': [
            '1. 检查脚本路径是否包含特殊字符',
            '2. 确保所有依赖文件都存在',
            '3. 尝试使用英文路径'
        ]
    },
    'MemoryError': {
        'reason': '内存不足',
        'solutions': [
            '1. 关闭其他占用内存的程序',
            '2. 禁用LTO优化选项',
            '3. 减少并行编译任务数',
            '4. 增加虚拟内存'
        ]
    },
    'OSError: [WinError 206]': {
        'reason': '路径过长（超过260字符）',
        'solutions': [
            '1. 将项目移动到更短的路径（如C:\\proj）',
            '2. 启用Windows长路径支持',
            '3. 使用临时目录编译（程序会自动处理）'
        ]
    },
    'ImportError': {
        'reason': '模块导入失败',
        'solutions': [
            '1. 检查是否勾选了"递归扫描"选项',
            '2. 手动在"导入模块"框中添加缺失模块',
            '3. 检查依赖是否正确安装'
        ]
    },
    'failed to locate the': {
        'reason': 'Nuitka插件无法找到对应的Python包',
        'solutions': [
            '1. 检查依赖包是否正确安装到虚拟环境',
            '2. 尝试取消勾选"保虚拟环境"选项，重新打包',
            '3. 手动在虚拟环境中安装缺失的包',
            '4. 检查包名是否正确（如PySide6、PyQt5等）'
        ]
    },
    "PermissionError: [Errno 13] Permission denied": {
        'reason': '输出文件被占用或附加资源复制冲突',
        'brief': '目标文件正在被占用，最常见是 icon.ico 或旧版 exe 没有释放。',
        'quick_fix': '先关闭旧程序和系统托盘图标，再重新打包。',
        'solutions': [
            '1. 关闭正在运行的同名程序或系统托盘中的旧版本',
            '2. 检查杀毒软件是否锁定了输出目录中的文件',
            '3. 若错误指向 icon.ico，通常是图标附加复制冲突，重新打包即可',
            '4. 保持输出目录可写，避免手动打开 build/dist 临时目录中的文件'
        ]
    },
    "unknown plug-in": {
        'reason': 'Nuitka 插件名无效',
        'brief': '当前 Nuitka 不认识某个插件名，所以在编译前就中止了。',
        'quick_fix': '更新后的打包器会自动跳过不存在的插件，直接重新打包即可。',
        'solutions': [
            '1. 删除或跳过不存在的插件名（如旧配置里的 pynput、wx、zmq）',
            '2. 优先使用当前 Nuitka 自带的合法插件列表',
            '3. 如果只是某个包需要隐藏导入，不要误当成 --enable-plugin'
        ]
    }
}
ERROR_POPUP_CODE = """
import sys
import traceback
import ctypes
def show_error_and_exit(exc_type, exc_value, exc_tb):
    error_msg = ''.join(traceback.format_exception(exc_type, exc_value, exc_tb))
    try:
        ctypes.windll.user32.MessageBoxW(0, error_msg[:2000], "程序错误", 0x10)
    except Exception:
        print(f"致命错误:\\n{error_msg}")
        try:
            input("按回车键退出...")
        except Exception:
            pass
    sys.exit(1)
sys.excepthook = show_error_and_exit
"""
def contains_non_ascii(path):
    try:
        path.encode('ascii')
        return False
    except UnicodeEncodeError:
        return True
class BuildCache:
    """编译缓存管理器"""
    def __init__(self, cache_dir):
        self.cache_dir = cache_dir
        os.makedirs(cache_dir, exist_ok=True)
        self.cache_file = os.path.join(cache_dir, 'build_cache.json')
        self.cache_data = self._load_cache()
    def _load_cache(self):
        if os.path.exists(self.cache_file):
            try:
                with open(self.cache_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    def _save_cache(self):
        try:
            with open(self.cache_file, 'w', encoding='utf-8') as f:
                json.dump(self.cache_data, f, indent=2, ensure_ascii=False)
        except Exception:
            pass
    def get_file_hash(self, file_path):
        """计算文件哈希值"""
        try:
            hasher = hashlib.sha256()
            with open(file_path, 'rb') as f:
                for chunk in iter(lambda: f.read(8192), b''):
                    hasher.update(chunk)
            return hasher.hexdigest()
        except Exception:
            return None
    def check_cache(self, script_path, dependencies):
        """检查是否有可用的缓存"""
        script_hash = self.get_file_hash(script_path)
        if not script_hash:
            return None
        cache_key = os.path.abspath(script_path)
        if cache_key in self.cache_data:
            cached = self.cache_data[cache_key]
            if cached.get('hash') == script_hash and cached.get('dependencies') == sorted(dependencies):
                exe_path = cached.get('exe_path')
                if exe_path and os.path.exists(exe_path):
                    return exe_path
        return None
    def save_build(self, script_path, dependencies, exe_path):
        """保存编译结果到缓存"""
        script_hash = self.get_file_hash(script_path)
        if script_hash:
            cache_key = os.path.abspath(script_path)
            self.cache_data[cache_key] = {
                'hash': script_hash,
                'dependencies': sorted(dependencies),
                'exe_path': exe_path,
                'timestamp': time.time()
            }
            self._save_cache()
class DependencyManager:
    """依赖管理器 - 处理增量安装和冲突检测"""
    def __init__(self, cache_dir):
        self.cache_dir = cache_dir
        self.deps_file = os.path.join(cache_dir, 'installed_deps.json')
        self.installed = self._load_installed()
    def _load_installed(self):
        if os.path.exists(self.deps_file):
            try:
                with open(self.deps_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    def _save_installed(self):
        try:
            with open(self.deps_file, 'w', encoding='utf-8') as f:
                json.dump(self.installed, f, indent=2)
        except Exception:
            pass
    def get_new_packages(self, packages, venv_path):
        """获取需要新安装的包（增量安装）"""
        venv_key = os.path.abspath(venv_path)
        if not os.path.exists(venv_path):
            if venv_key in self.installed:
                del self.installed[venv_key]
                self._save_installed()
            return packages
        installed_in_venv = self.installed.get(venv_key, [])
        new_packages = [pkg for pkg in packages if pkg not in installed_in_venv]
        return new_packages
    def mark_installed(self, packages, venv_path):
        """标记包已安装"""
        venv_key = os.path.abspath(venv_path)
        if venv_key not in self.installed:
            self.installed[venv_key] = []
        self.installed[venv_key].extend(packages)
        self.installed[venv_key] = list(set(self.installed[venv_key]))
        self._save_installed()
    def check_conflicts(self, packages):
        """检测依赖冲突"""
        conflicts = []
        package_dict = {}
        for pkg_spec in packages:
            pkg_name = re.split(r'[=<>!~]', pkg_spec)[0].lower()
            package_dict[pkg_name] = pkg_spec
        for pkg_name, pkg_spec in package_dict.items():
            if pkg_name in DEPENDENCY_CONFLICTS:
                rules = DEPENDENCY_CONFLICTS[pkg_name]
                for dep_pattern, required_version in rules.items():
                    dep_name = re.split(r'[=<>!~]', dep_pattern)[0].lower()
                    if dep_name in package_dict:
                        conflicts.append({
                            'package': pkg_name,
                            'conflict_with': dep_pattern,
                            'requirement': required_version,
                            'current': package_dict.get(dep_name, 'unknown')
                        })
        return conflicts
class NetworkChecker:
    """网络连接健康检查器"""
    @staticmethod
    def check_internet():
        """检查互联网连接"""
        try:
            socket.create_connection(("8.8.8.8", 53), timeout=3)
            return True
        except OSError:
            return False
    @staticmethod
    def test_mirror_speed(mirror_info, timeout=5):
        """测试镜像源速度"""
        try:
            import urllib.request
            start_time = time.time()
            req = urllib.request.Request(mirror_info['url'], headers={'User-Agent': 'pip/21.0'})
            urllib.request.urlopen(req, timeout=timeout)
            elapsed = time.time() - start_time
            return elapsed
        except Exception:
            return float('inf')
    @staticmethod
    def get_fastest_mirror():
        """获取最快的镜像源"""
        if not NetworkChecker.check_internet():
            return None
        results = []
        for mirror in PYPI_MIRRORS:
            speed = NetworkChecker.test_mirror_speed(mirror, timeout=3)
            results.append((mirror, speed))
        results.sort(key=lambda x: x[1])
        if results and results[0][1] < float('inf'):
            return results[0][0]
        return None
class ResourceLimiter:
    """资源限制器 - 限制编译进程的CPU和内存使用"""
    @staticmethod
    def set_process_limits(process, max_memory_mb=None, cpu_affinity=None):
        """设置进程资源限制"""
        try:
            p = psutil.Process(process.pid)
            if cpu_affinity:
                available_cpus = list(range(psutil.cpu_count()))
                if cpu_affinity < len(available_cpus):
                    p.cpu_affinity(available_cpus[:cpu_affinity])
            p.nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
            return True
        except Exception:
            return False
    @staticmethod
    def monitor_process_resources(process, max_memory_mb=4096, callback=None):
        """监控进程资源使用"""
        try:
            p = psutil.Process(process.pid)
            memory_mb = p.memory_info().rss / (1024 * 1024)
            cpu_percent = p.cpu_percent(interval=1)
            if callback:
                callback(memory_mb, cpu_percent)
            if max_memory_mb and memory_mb > max_memory_mb:
                return False, f"内存使用超限: {memory_mb:.0f}MB > {max_memory_mb}MB"
            return True, None
        except Exception as e:
            return True, None
class PackagerWorker(QObject):
    log_message = pyqtSignal(str)
    progress_update = pyqtSignal(int, str)
    finished = pyqtSignal(bool, str)
    def __init__(self, file_path, icon_path=None, keep_venv=False, additional_files=None, use_upx=False, hide_console=True, exclude_modules=None, include_modules=None, add_error_popup=False, use_lto=True, python_optimize=True, scan_project=False, use_antibloat=False, use_pyqt_widgets_trim=False, probe_duration=3):
        super().__init__()
        self.process = None
        self.file_path = file_path
        self.project_dir = os.path.dirname(file_path)
        self.icon_path = icon_path
        self.keep_venv = keep_venv
        self.additional_files = additional_files or []
        self.use_upx = use_upx
        self.hide_console = hide_console
        self.exclude_modules = exclude_modules or []
        self.use_lto = use_lto
        self.python_optimize = python_optimize
        self.scan_project = scan_project
        self.include_modules = include_modules or []
        self.add_error_popup = add_error_popup
        self.use_antibloat = use_antibloat
        self.use_pyqt_widgets_trim = use_pyqt_widgets_trim
        self._is_cancelled = False
        self.local_modules = set()
        self.compile_start_time = None
        self.estimated_compile_seconds = 120
        self.last_progress_value = 50
        self.detected_modules_count = 0
        self.project_files_count = 0
        self.probe_duration = probe_duration  # 用户可配置的探测时长
        self._shown_short_error_hints = set()
        self.supported_nuitka_plugins = None
        self.MAX_PROBE_RETRIES = 20
        if getattr(sys, 'frozen', False):
            self.base_tool_dir = os.path.dirname(sys.executable)
        else:
            self.base_tool_dir = os.path.dirname(os.path.abspath(__file__))
        cache_root = os.path.join(self.base_tool_dir, 'cache')
        self.build_cache = BuildCache(cache_root)
        self.dep_manager = DependencyManager(cache_root)
        self.fastest_mirror = None
    def cancel(self):
        self._is_cancelled = True
        if self.process:
            try:
                self.process.terminate()
            except Exception:
                pass
    def _copy_project_files(self, src, dst):
        self.log_message.emit(f"  同步项目文件到临时目录...")
        ignore_dirs = {'.git', '.venv', 'venv', '__pycache__', 'build', 'dist', '.idea', '.vscode'}
        for root, dirs, files in os.walk(src):
            dirs[:] = [d for d in dirs if d not in ignore_dirs]
            rel = os.path.relpath(root, src)
            target_dir = os.path.join(dst, rel)
            os.makedirs(target_dir, exist_ok=True)
            for f in files:
                try:
                    src_file = os.path.join(root, f)
                    dst_file = os.path.join(target_dir, f)
                    if not os.path.exists(dst_file) or os.path.getmtime(src_file) > os.path.getmtime(dst_file):
                        shutil.copy2(src_file, dst_file)
                except (IOError, OSError, PermissionError) as e:
                    self.log_message.emit(f"  ⚠ 复制文件失败(已跳过): {os.path.basename(src_file)} -> {e}")
    def _copy_runtime_icon(self, ico_path, output_dir):
        if not ico_path or not os.path.exists(ico_path) or not os.path.isdir(output_dir):
            return False
        dest_icon = os.path.join(output_dir, 'icon.ico')
        for attempt in range(3):
            try:
                if os.path.exists(dest_icon):
                    os.remove(dest_icon)
                shutil.copy2(ico_path, dest_icon)
                self.log_message.emit(f"  ✓ 已复制运行时图标: {dest_icon}")
                return True
            except PermissionError as e:
                self._emit_short_error_hint(str(e), extra_text='  ⚠ 人话: 输出目录里的 icon.ico 正被占用，通常是旧程序或托盘图标还没退出。')
                if attempt == 2:
                    self.log_message.emit(f"  ⚠ 运行时图标复制失败: {e}")
                else:
                    time.sleep(0.4)
            except Exception as e:
                self.log_message.emit(f"  ⚠ 运行时图标复制失败: {e}")
                return False
        return False
    def _emit_short_error_hint(self, text, extra_text=None):
        if not text:
            return
        lowered_text = text.lower()
        hint_key = None
        hint_text = extra_text
        if 'permissionerror: [errno 13] permission denied' in lowered_text and 'icon.ico' in lowered_text:
            hint_key = 'permission_icon'
            if hint_text is None:
                hint_text = '  ⚠ 人话: 图标文件被占用或复制冲突。先关闭旧程序和托盘图标，再重试。'
        elif 'permissionerror: [errno 13] permission denied' in lowered_text:
            hint_key = 'permission_generic'
            if hint_text is None:
                hint_text = '  ⚠ 人话: 输出文件正在被占用，或当前目录没有写入权限。先关闭旧程序后再试。'
        elif 'unknown plug-in' in lowered_text:
            hint_key = 'unknown_plugin'
            if hint_text is None:
                hint_text = '  ⚠ 人话: 当前 Nuitka 不认识某个插件名，通常是把普通依赖误当成插件了。'
        elif "there is no qt plugin family 'qwindows'" in lowered_text:
            hint_key = 'qt_plugin_family'
            if hint_text is None:
                hint_text = '  ⚠ 人话: qwindows 不是 Qt 插件家族名，这个参数写法不对。'
        if hint_key and hint_key not in self._shown_short_error_hints:
            self._shown_short_error_hints.add(hint_key)
            self.log_message.emit(hint_text)
    def _get_supported_nuitka_plugins(self, python_exe):
        if self.supported_nuitka_plugins is not None:
            return self.supported_nuitka_plugins
        plugins = set()
        try:
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            startupinfo.wShowWindow = subprocess.SW_HIDE
            result = subprocess.run(
                [python_exe, '-m', 'nuitka', '--plugin-list'],
                capture_output=True,
                text=True,
                timeout=20,
                startupinfo=startupinfo,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            plugin_output = (result.stdout or '') + '\n' + (result.stderr or '')
            for line in plugin_output.splitlines():
                match = re.match(r'^\s*([a-z0-9][a-z0-9\-]*)\s{2,}', line)
                if match:
                    plugins.add(match.group(1))
        except Exception as e:
            self.log_message.emit(f"  ⚠ 获取 Nuitka 插件列表失败，改用内置插件名单: {e}")
        if not plugins:
            plugins = set(FALLBACK_NUITKA_PLUGINS)
        self.supported_nuitka_plugins = plugins
        return plugins
    def _is_temp_python(self, path):
        exclude_patterns = [
            'onefile_',
            'AppData\\Local\\Temp',
            'AppData/Local/Temp',
            '\\Temp\\nuitka',
            '/tmp/nuitka',
            '_MEI',
        ]
        for pattern in exclude_patterns:
            if pattern in path:
                return True
        return False
    def _find_system_python(self):
        is_frozen = getattr(sys, 'frozen', False)
        is_nuitka = '__compiled__' in dir() or '__nuitka__' in dir()
        is_temp_exe = self._is_temp_python(sys.executable)
        if not is_frozen and not is_nuitka and not is_temp_exe:
            return sys.executable
        for cmd in ['py', 'python', 'python3']:
            try:
                result = subprocess.run(
                    [cmd, '--version'],
                    capture_output=True,
                    text=True,
                    timeout=8,
                    creationflags=subprocess.CREATE_NO_WINDOW
                )
                if result.returncode == 0 and 'Python' in result.stdout:
                    where_result = subprocess.run(
                        ['where', cmd],
                        capture_output=True,
                        text=True,
                        timeout=5,
                        creationflags=subprocess.CREATE_NO_WINDOW
                    )
                    if where_result.returncode == 0:
                        for line in where_result.stdout.strip().split('\n'):
                            python_path = line.strip()
                            if os.path.exists(python_path) and not self._is_temp_python(python_path):
                                return python_path
            except Exception:
                continue
        return None
    def _unzip_file(self, file_path, extract_to):
        try:
            if file_path.lower().endswith('.7z'):
                seven_zip = os.path.join(self.base_tool_dir, 'plugins', '7za.exe')
                if not os.path.exists(seven_zip):
                     self.log_message.emit("✗ 未找到 7za.exe，无法解压 .7z 文件")
                     return False
                cmd = [seven_zip, 'x', file_path, f'-o{extract_to}', '-y']
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                startupinfo.wShowWindow = subprocess.SW_HIDE
                proc = subprocess.run(
                    cmd, 
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.PIPE,
                    startupinfo=startupinfo,
                    creationflags=subprocess.CREATE_NO_WINDOW,
                    encoding='utf-8',
                    errors='replace'
                )
                if proc.returncode == 0:
                    return True
                else:
                    stderr_msg = proc.stderr if proc.stderr else "未知错误"
                    self.log_message.emit(f"  ✗ 7z解压失败: {stderr_msg}")
                    return False
            else:
                with zipfile.ZipFile(file_path, 'r') as zip_ref:
                    zip_ref.extractall(extract_to)
                return True
        except Exception as e:
            self.log_message.emit(f"✗ 解压异常: {e}")
            return False
    def _prepare_build_tools(self):
            """并行解压并配置 MinGW, Nuitka, CCache 等工具"""
            self.log_message.emit("  正在并行准备构建工具 (MinGW, Nuitka, CCache)...")
            plugins_dir = os.path.join(self.base_tool_dir, 'plugins')
            temp_root = os.path.join(self.base_tool_dir, 'Temp')
            os.makedirs(temp_root, exist_ok=True)
            mingw_archive = os.path.join(plugins_dir, 'mingw64.7z')
            if not os.path.exists(mingw_archive): mingw_archive = os.path.join(plugins_dir, 'mingw64.zip')
            nuitka_archive = os.path.join(plugins_dir, 'Nuitka.7z')
            if not os.path.exists(nuitka_archive): nuitka_archive = os.path.join(plugins_dir, 'Nuitka.zip')
            mingw_extract_dir = os.path.join(temp_root, '_internal_mingw')
            nuitka_extract_dir = os.path.join(temp_root, '_internal_nuitka_source')
            tasks_msg = []
            if os.path.exists(mingw_archive) and not os.path.exists(mingw_extract_dir):
                tasks_msg.append("mingw64.7z")
            if os.path.exists(nuitka_archive):
                tasks_msg.append("Nuitka.7z") 
            if tasks_msg:
                self.log_message.emit(f"  解压中: {'、'.join(tasks_msg)}")
            futures = []
            self.local_nuitka_source = None 
            with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
                if os.path.exists(mingw_archive) and not os.path.exists(mingw_extract_dir):
                    futures.append(executor.submit(self._unzip_file, mingw_archive, mingw_extract_dir))
                elif os.path.exists(mingw_extract_dir):
                    self.log_message.emit("  ✓ 检测到已解压的 MinGW")
                if os.path.exists(nuitka_archive):
                    if os.path.exists(nuitka_extract_dir):
                        try: shutil.rmtree(nuitka_extract_dir) 
                        except: pass
                    futures.append(executor.submit(self._unzip_file, nuitka_archive, nuitka_extract_dir))
            for f in concurrent.futures.as_completed(futures):
                pass 
            if tasks_msg:
                self.log_message.emit("  ✓ 全部解压完成")
            mingw_bin = os.path.join(mingw_extract_dir, 'mingw64', 'bin')
            if not os.path.exists(mingw_bin): mingw_bin = os.path.join(mingw_extract_dir, 'bin')
            if os.path.exists(mingw_bin) or shutil.which("gcc"):
                if os.path.exists(mingw_bin):
                    current_path = os.environ.get('PATH', '')
                    if mingw_bin not in current_path:
                        os.environ['PATH'] = mingw_bin + os.pathsep + current_path
                    self.log_message.emit(f"  ✓ MinGW 环境变量已激活")
                else:
                    self.log_message.emit(f"  ✓ 使用系统 GCC")
            else:
                self.log_message.emit("  ⚠ 未检测到 GCC 环境，Nuitka 将尝试自动下载")
            if plugins_dir not in os.environ.get('PATH', ''):
                os.environ['PATH'] = plugins_dir + os.pathsep + os.environ.get('PATH', '')
            ccache_exe = os.path.join(plugins_dir, 'ccache.exe')
            if os.path.exists(ccache_exe):
                safe_cache_root = os.environ.get('LOCALAPPDATA', os.environ.get('TEMP', 'C:\\Temp'))
                ccache_dir = os.path.join(safe_cache_root, 'Nuitka_CCache')
                os.makedirs(ccache_dir, exist_ok=True)
                os.environ['CCACHE_DIR'] = ccache_dir
                os.environ['CCACHE_COMPRESS'] = 'true'
                self.log_message.emit("  ✓ CCache 缓存加速已启用")
            if os.path.exists(nuitka_extract_dir):
                target_path = nuitka_extract_dir
                if not os.path.exists(os.path.join(target_path, 'setup.py')):
                    for item in os.listdir(target_path):
                        sub = os.path.join(target_path, item)
                        if os.path.isdir(sub) and os.path.exists(os.path.join(sub, 'setup.py')):
                            target_path = sub
                            break
                self.local_nuitka_source = target_path
                self.log_message.emit(f"  ✓ 预备本地 Nuitka 源码")
    def _install_python(self):
        self.log_message.emit("  尝试使用本地安装包安装Python...")
        python_installer_path = None
        plugins_dir = os.path.join(self.base_tool_dir, 'plugins')
        if os.path.isdir(plugins_dir):
            for item in os.listdir(plugins_dir):
                if item.lower().startswith('python') and item.lower().endswith('.exe'):
                    python_installer_path = os.path.join(plugins_dir, item)
                    break
        if not python_installer_path:
            self.log_message.emit(f"✗ 错误：在 {plugins_dir} 文件夹中未找到Python安装程序 (.exe)。")
            return None
        self.log_message.emit(f"  找到安装程序: {os.path.basename(python_installer_path)}")
        self.log_message.emit("  开始无人值守安装，这可能需要几分钟...")
        install_cmd = [
            python_installer_path,
            '/passive',
            'InstallAllUsers=1',
            'PrependPath=1',
            'Include_test=0'
        ]
        if not self._run_command(install_cmd, self.base_tool_dir, timeout=600):
            self.log_message.emit("✗ Python安装失败。请查看上面的日志获取详细信息。")
            return None
        self.log_message.emit("  ✓ 安装程序执行完毕。现在开始查找Python可执行文件...")
        search_roots = []
        if 'ProgramFiles' in os.environ:
            search_roots.append(os.environ['ProgramFiles'])
        if 'SystemDrive' in os.environ:
            program_files_on_system_drive = os.path.join(os.environ['SystemDrive'], 'Program Files')
            if os.path.isdir(program_files_on_system_drive):
                search_roots.append(program_files_on_system_drive)
        search_roots = list(dict.fromkeys(search_roots))
        version_dirs = ['Python310', 'Python312', 'Python311', 'Python3']
        for root in search_roots:
            for vdir in version_dirs:
                path = os.path.join(root, vdir, 'python.exe')
                if os.path.exists(path):
                    self.log_message.emit(f"  ✓ 在 {path} 找到新安装的Python。")
                    return path
        self.log_message.emit("⚠ 未能在标准路径找到新安装的Python。将尝试使用 'where' 命令作为备用方案。")
        try:
            where_result = subprocess.run(
                ['where', 'python'],
                capture_output=True,
                text=True,
                timeout=10,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            if where_result.returncode == 0:
                for line in where_result.stdout.strip().split('\n'):
                    python_path = line.strip()
                    if os.path.exists(python_path) and 'python.exe' in python_path.lower() and not self._is_temp_python(python_path) and 'WindowsApps' not in python_path:
                        self.log_message.emit(f"  ✓ 'where' 命令找到Python: {python_path}")
                        return python_path
        except Exception as e:
            self.log_message.emit(f"  'where' 命令执行失败: {e}")
        self.log_message.emit("✗ 安装后无法定位python.exe。请检查安装是否成功，或手动将其路径添加到系统PATH。")
        return None
    def _check_disk_space(self, path, required_mb=MIN_DISK_SPACE_MB):
        try:
            import ctypes
            free_bytes = ctypes.c_ulonglong(0)
            ctypes.windll.kernel32.GetDiskFreeSpaceExW(ctypes.c_wchar_p(path), None, None, ctypes.pointer(free_bytes))
            free_mb = free_bytes.value / (1024 * 1024)
            return free_mb >= required_mb, free_mb
        except Exception:
            return True, 0
    def _pip_install_with_fallback(self, pip_exe, packages, cwd):
        if not packages:
            return True
        venv_dir = os.path.join(cwd, 'venv')
        if not os.path.exists(venv_dir) or not os.path.exists(os.path.join(venv_dir, 'Scripts', 'python.exe')):
            venv_key = os.path.abspath(venv_dir)
            if venv_key in self.dep_manager.installed:
                del self.dep_manager.installed[venv_key]
                self.dep_manager._save_installed()
            new_packages = packages
        else:
            try:
                result = subprocess.run(
                    [pip_exe, 'list', '--format=freeze'],
                    capture_output=True,
                    text=True,
                    timeout=10,
                    creationflags=subprocess.CREATE_NO_WINDOW
                )
                if result.returncode == 0:
                    installed_packages = set()
                    for line in result.stdout.split('\n'):
                        if '==' in line:
                            pkg_name = line.split('==')[0].strip().lower()
                            installed_packages.add(pkg_name)
                    new_packages = []
                    for pkg in packages:
                        pkg_name = re.split(r'[=<>!~]', pkg)[0].strip().lower()
                        if pkg_name not in installed_packages:
                            new_packages.append(pkg)
                else:
                    new_packages = packages
            except Exception:
                new_packages = packages
        if len(new_packages) < len(packages):
            skipped = set(packages) - set(new_packages)
            self.log_message.emit(f"  ℹ 增量安装：跳过已安装的 {len(skipped)} 个包")
            if not new_packages:
                self.log_message.emit("  ✓ 所有包均已安装，跳过")
                return True
            packages = new_packages
        conflicts = self.dep_manager.check_conflicts(packages)
        if conflicts:
            self.log_message.emit("  ⚠ 检测到潜在的依赖冲突:")
            for conflict in conflicts:
                self.log_message.emit(f"    - {conflict['package']} 与 {conflict['conflict_with']} 可能不兼容")
                self.log_message.emit(f"      建议: {conflict['requirement']}")
        packages_to_install = set(packages)
        offline_pkgs_dir = os.path.join(self.base_tool_dir, 'plugins', 'offline_pkgs')
        if os.path.isdir(offline_pkgs_dir):
            self.log_message.emit(f"  在本地包源中搜索: {offline_pkgs_dir}")
            local_packages_found = []
            available_wheels = {os.path.basename(f).lower() for f in glob(os.path.join(offline_pkgs_dir, '*.whl'))}
            remaining_packages = set()
            for pkg_spec in packages_to_install:
                pkg_name_norm = re.split(r'[=<>!~]', pkg_spec)[0].lower().replace('_', '-')
                pkg_name_underscore = pkg_name_norm.replace('-', '_')
                found_wheel = False
                for wheel_name in available_wheels:
                    if wheel_name.startswith(pkg_name_norm + '-') or wheel_name.startswith(pkg_name_underscore + '-'):
                        local_packages_found.append(pkg_spec)
                        found_wheel = True
                        break
                if not found_wheel:
                    remaining_packages.add(pkg_spec)
            if local_packages_found:
                self.log_message.emit(f"  发现本地包: {local_packages_found}")
                install_cmd_local = [pip_exe, 'install', '--no-index', '--no-cache-dir', '--find-links', offline_pkgs_dir] + local_packages_found
                if self._run_command(install_cmd_local, cwd):
                    self.log_message.emit("  ✓ 本地包安装成功。")
                    self.dep_manager.mark_installed(local_packages_found, venv_dir)
                    packages_to_install = remaining_packages
                else:
                    self.log_message.emit("  ✗ 本地包安装失败，将尝试从网络安装所有包。")
            else:
                 self.log_message.emit("  未在本地源中找到匹配的包。")
        else:
            self.log_message.emit("  ⚠ 未找到 offline_pkgs 目录，将完全从网络安装。")
        if not packages_to_install:
            return True
        self.log_message.emit(f"  准备从网络安装: {list(packages_to_install)}")
        if not NetworkChecker.check_internet():
            self.log_message.emit("  ✗ 网络连接失败，无法从网络安装依赖")
            return False
        if not self.fastest_mirror:
            self.log_message.emit("  正在测试镜像源速度...")
            self.fastest_mirror = NetworkChecker.get_fastest_mirror()
            if self.fastest_mirror:
                self.log_message.emit(f"  ✓ 最快镜像源: {self.fastest_mirror['name']}")
        mirrors_to_try = []
        if self.fastest_mirror:
            mirrors_to_try.append(self.fastest_mirror)
        for mirror in PYPI_MIRRORS:
            if mirror not in mirrors_to_try:
                mirrors_to_try.append(mirror)
        for i, mirror_info in enumerate(mirrors_to_try):
            if self._is_cancelled: return False
            mirror = mirror_info['url']
            mirror_name = mirror_info.get('name', mirror)
            self.log_message.emit(f"  尝试使用镜像源 {i+1}/{len(mirrors_to_try)}: {mirror_name}")
            host = mirror_info.get('host')
            install_cmd_remote = [pip_exe, 'install', '--no-cache-dir', '-i', mirror]
            if host:
                install_cmd_remote.extend(['--trusted-host', host])
            install_cmd_remote.extend(list(packages_to_install))
            if self._run_command(install_cmd_remote, cwd):
                self.log_message.emit("  ✓ 网络依赖安装成功。")
                self.dep_manager.mark_installed(list(packages_to_install), venv_dir)
                return True
            self.log_message.emit(f"  ⚠ 使用镜像 {mirror_name} 安装失败，尝试下一个...")
        self.log_message.emit("✗ 所有镜像源均尝试失败，依赖安装失败。")
        return False
    def _run_command(self, command, cwd, env=None, output_capture_list=None, timeout=1800, progress_callback=None):
        if self._is_cancelled:
            return False
        command_str = ' '.join(f'"{c}"' if ' ' in c else c for c in command)
        self.log_message.emit(f"▶ 执行: {command_str}")
        process_env = os.environ.copy()
        keys_to_remove = [k for k in process_env.keys() if k.startswith('NUITKA_')]
        for k in keys_to_remove:
            del process_env[k]
        if 'PYTHONPATH' in process_env:
            del process_env['PYTHONPATH']
        process_env['PYTHONUNBUFFERED'] = '1'
        process_env['PYTHONIOENCODING'] = 'utf-8'
        plugins_dir = os.path.join(self.base_tool_dir, 'plugins')
        if plugins_dir not in process_env.get('PATH', ''):
            process_env['PATH'] = plugins_dir + os.pathsep + process_env.get('PATH', '')
        def reader_thread(pipe, queue):
            try:
                for line_bytes in iter(pipe.readline, b''):
                    queue.put(line_bytes)
            finally:
                pipe.close()
        try:
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            startupinfo.wShowWindow = subprocess.SW_HIDE
            creationflags = subprocess.CREATE_NEW_CONSOLE
            self.process = subprocess.Popen(
                command,
                cwd=cwd,
                env=process_env,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                stdin=subprocess.DEVNULL,
                text=False,
                startupinfo=startupinfo,
                creationflags=creationflags
            )
            if 'nuitka' in command_str.lower():
                cpu_count = os.cpu_count() or 2
                max_cpus = max(1, cpu_count - 1)  
                max_memory_mb = 4096  
                ResourceLimiter.set_process_limits(self.process, cpu_affinity=max_cpus)
                self.log_message.emit(f"  ℹ 资源限制: CPU核心≤{max_cpus}, 内存≤{max_memory_mb}MB")
            q = Queue()
            t = threading.Thread(target=reader_thread, args=(self.process.stdout, q))
            t.daemon = True
            t.start()
            start_time = time.time()
            while self.process.poll() is None:
                if self._is_cancelled:
                    self.process.terminate()
                    try:
                        self.process.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        self.process.kill()
                    self.log_message.emit("  ✗ 命令被用户取消")
                    return False
                if time.time() - start_time > timeout:
                    self.process.terminate()
                    try:
                        self.process.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        self.process.kill()
                    self.log_message.emit(f"✗ 命令超时 ({timeout}秒)")
                    return False
                try:
                    line_bytes = q.get(timeout=0.1)
                    try:
                        line = line_bytes.decode('utf-8', errors='replace').strip()
                    except:
                        line = str(line_bytes)
                    if line:
                        skip_patterns = [
                            'Plugin is defined as always enabled, no need to enable it',
                            'For the obsolete PyQt5 the Nuitka support is incomplete',
                            'For the obsolete PyQt6 the Nuitka support is incomplete',
                            'Threading, callbacks to compiled functions, etc. may not be working',
                            'Complex topic! More information can be found at',
                            'WARNING: There was an error checking the latest version of pip',
                        ]
                        should_skip = any(pattern in line for pattern in skip_patterns)
                        if not should_skip:
                            self._emit_short_error_hint(line)
                            self.log_message.emit("  " + line)
                            if progress_callback:
                                progress_callback(line)
                            if output_capture_list is not None:
                                output_capture_list.append(line)
                        else:
                            if output_capture_list is not None:
                                output_capture_list.append(line)
                except Empty:
                    continue
            t.join(timeout=1)
            while not q.empty():
                line_bytes = q.get_nowait()
                try:
                    line = line_bytes.decode('utf-8', errors='replace').strip()
                except:
                    line = str(line_bytes)
                if line:
                    skip_patterns = [
                        'Plugin is defined as always enabled, no need to enable it',
                        'For the obsolete PyQt5 the Nuitka support is incomplete',
                        'For the obsolete PyQt6 the Nuitka support is incomplete',
                        'Threading, callbacks to compiled functions, etc. may not be working',
                        'Complex topic! More information can be found at',
                        'WARNING: There was an error checking the latest version of pip',
                    ]
                    should_skip = any(pattern in line for pattern in skip_patterns)
                    if not should_skip:
                        self._emit_short_error_hint(line)
                        self.log_message.emit("  " + line)
                        if output_capture_list is not None:
                            output_capture_list.append(line)
                    else:
                        if output_capture_list is not None:
                            output_capture_list.append(line)
            exit_code = self.process.returncode
            if exit_code != 0:
                self.log_message.emit(f"✗ 命令返回码: {exit_code}")
                return False
            return True
        except Exception as e:
            error_msg = f"✗ 进程执行错误: {e}"
            self.log_message.emit(error_msg)
            if output_capture_list is not None:
                output_capture_list.append(error_msg)
            return False
        finally:
            if self.process and self.process.poll() is None:
                try:
                    self.process.kill()
                except Exception:
                    pass
            self.process = None
    def _normalize_module_name(self, name):
        return name.lower().strip().replace('-', '_')
    def _parse_imports_from_file(self, file_path):
        imports = set()
        try:
            with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                content = f.read()
            tree = ast.parse(content)
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        module_name = alias.name.split('.')[0]
                        imports.add(module_name)
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        module_name = node.module.split('.')[0]
                        imports.add(module_name)
                elif isinstance(node, ast.Call):
                    if isinstance(node.func, ast.Name) and node.func.id == '__import__':
                        if node.args and isinstance(node.args[0], ast.Constant):
                            module_name = str(node.args[0].value).split('.')[0]
                            imports.add(module_name)
                    elif isinstance(node.func, ast.Attribute):
                        if node.func.attr == 'import_module':
                            if isinstance(node.func.value, ast.Name) and node.func.value.id == 'importlib':
                                if node.args and isinstance(node.args[0], ast.Constant):
                                    module_name = str(node.args[0].value).split('.')[0]
                                    imports.add(module_name)
        except SyntaxError as e:
            self.log_message.emit(f"⚠ 语法错误，使用正则解析: {e}")
            imports = self._parse_imports_regex(file_path)
        except Exception as e:
            self.log_message.emit(f"⚠ AST解析失败: {e}")
            imports = self._parse_imports_regex(file_path)
        normalized_stdlib = {self._normalize_module_name(m) for m in STDLIB_MODULES}
        third_party = {m for m in imports if self._normalize_module_name(m) not in normalized_stdlib}
        return third_party
    def _parse_imports_regex(self, file_path):
        imports = set()
        import_pattern = r'^(?:from\s+([a-zA-Z_][a-zA-Z0-9_]*)|import\s+([a-zA-Z_][a-zA-Z0-9_]*))'
        dynamic_import_pattern = r'(?:__import__|importlib\.import_module)\s*\(\s*[\'"]([a-zA-Z_][a-zA-Z0-9_\.]*)[\'"]'
        try:
            with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                content = f.read()
                for line in content.split('\n'):
                    line = line.split('#')[0].strip()
                    match = re.match(import_pattern, line)
                    if match:
                        module = match.group(1) or match.group(2)
                        if module:
                            imports.add(module)
                for match in re.finditer(dynamic_import_pattern, content):
                    module = match.group(1).split('.')[0]
                    imports.add(module)
        except Exception:
            pass
        return imports
    def _populate_local_modules(self):
        """预先识别项目中的本地模块，防止pip误安装"""
        self.local_modules = set()
        skip_dirs = {'venv', '.venv', '__pycache__', '.git', 'node_modules', '.idea', 'build', 'dist', 'test', 'tests'}
        try:
            for root, dirs, files in os.walk(self.project_dir):
                dirs[:] = [d for d in dirs if d not in skip_dirs and not d.startswith('.')]
                for file in files:
                    if file.endswith(('.py', '.pyw')):
                        name = os.path.splitext(file)[0]
                        if name.isidentifier() and name != '__init__':
                            self.local_modules.add(name)
                        if name == '__init__':
                            pkg_name = os.path.basename(root)
                            if pkg_name.isidentifier():
                                self.local_modules.add(pkg_name)
        except Exception as e:
            self.log_message.emit(f"  ⚠ 识别本地模块警告: {e}")
    def _scan_project_files(self):
        all_imports = set()
        py_files = []
        skip_dirs = {'venv', '.venv', '__pycache__', '.git', 'node_modules', '.idea', 'build', 'dist', 'test', 'tests'}
        
        # 第一步：收集所有Python文件
        for root, dirs, files in os.walk(self.project_dir):
            dirs[:] = [d for d in dirs if d not in skip_dirs]
            rel_path = os.path.relpath(root, self.project_dir)
            is_root = (rel_path == '.')
            if not is_root:
                package_parts = rel_path.split(os.sep)
                if package_parts and package_parts[0] not in skip_dirs:
                    self.local_modules.add(package_parts[0])
            for file in files:
                if file.endswith('.py') or file.endswith('.pyw'):
                    if not is_root:
                        module_name = os.path.splitext(file)[0]
                        if module_name != '__init__':
                            full_module_path = '.'.join(rel_path.split(os.sep) + [module_name])
                            self.local_modules.add(full_module_path)
                    if not self._is_test_file(file):
                        file_path = os.path.join(root, file)
                        py_files.append(file_path)
        
        self.log_message.emit(f"  扫描到 {len(py_files)} 个Python文件")
        self.project_files_count = len(py_files)
        
        if self.local_modules:
            self.log_message.emit(f"  识别到本地模块: {list(self.local_modules)}")
        
        # 第二步：使用多进程并行解析文件
        if len(py_files) > 10:  # 文件数量超过10个时使用多进程
            self.log_message.emit(f"  使用多进程加速解析（文件数: {len(py_files)}）...")
            try:
                import multiprocessing
                from multiprocessing import Pool
                
                # 使用CPU核心数-1，最少1个，最多4个进程
                cpu_count = multiprocessing.cpu_count()
                num_processes = max(1, min(4, cpu_count - 1))
                
                with Pool(processes=num_processes) as pool:
                    # 分批处理，每批显示进度
                    batch_size = max(10, len(py_files) // 10)
                    results = []
                    
                    for i in range(0, len(py_files), batch_size):
                        if self._is_cancelled:
                            pool.terminate()
                            break
                        
                        batch = py_files[i:i+batch_size]
                        batch_results = pool.map(self._parse_imports_from_file_static, batch)
                        results.extend(batch_results)
                        
                        progress = min(100, int((i + len(batch)) / len(py_files) * 100))
                        self.log_message.emit(f"  解析进度: {progress}% ({i + len(batch)}/{len(py_files)})")
                    
                    # 合并所有结果
                    for imports in results:
                        all_imports.update(imports)
                        
            except Exception as e:
                self.log_message.emit(f"  ⚠ 多进程解析失败，回退到单线程: {e}")
                # 回退到单线程处理
                for i, py_file in enumerate(py_files, 1):
                    if self._is_cancelled:
                        break
                    try:
                        imports = self._parse_imports_from_file(py_file)
                        all_imports.update(imports)
                        if i % 10 == 0 or i == len(py_files):
                            self.log_message.emit(f"  解析进度: {int(i/len(py_files)*100)}% ({i}/{len(py_files)})")
                    except Exception as e:
                        self.log_message.emit(f"  ⚠ 解析失败: {os.path.basename(py_file)}: {e}")
        else:
            # 文件少时直接单线程处理
            for py_file in py_files:
                try:
                    imports = self._parse_imports_from_file(py_file)
                    all_imports.update(imports)
                except Exception as e:
                    self.log_message.emit(f"  ⚠ 解析失败: {os.path.basename(py_file)}: {e}")
        
        return all_imports
    
    @staticmethod
    def _parse_imports_from_file_static(file_path):
        """静态方法版本的导入解析，用于多进程"""
        imports = set()
        try:
            with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                content = f.read()
            tree = ast.parse(content)
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        module_name = alias.name.split('.')[0]
                        imports.add(module_name)
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        module_name = node.module.split('.')[0]
                        imports.add(module_name)
                elif isinstance(node, ast.Call):
                    if isinstance(node.func, ast.Name) and node.func.id == '__import__':
                        if node.args and isinstance(node.args[0], ast.Constant):
                            module_name = str(node.args[0].value).split('.')[0]
                            imports.add(module_name)
                    elif isinstance(node.func, ast.Attribute):
                        if node.func.attr == 'import_module':
                            if isinstance(node.func.value, ast.Name) and node.func.value.id == 'importlib':
                                if node.args and isinstance(node.args[0], ast.Constant):
                                    module_name = str(node.args[0].value).split('.')[0]
                                    imports.add(module_name)
        except:
            pass
        return imports
    def _is_test_file(self, filename):
        test_patterns = ['test_', '_test.py', 'tests_', '_tests.py', 'conftest.py']
        filename_lower = filename.lower()
        for pattern in test_patterns:
            if pattern in filename_lower:
                return True
        return False
    def _parse_requirements_txt(self):
        packages = set()
        req_files = ['requirements.txt', 'requirements-dev.txt', 'requirements_dev.txt', 'requirements-prod.txt']
        for req_file in req_files:
            req_path = os.path.join(self.project_dir, req_file)
            if os.path.exists(req_path):
                self.log_message.emit(f"  解析 {req_file}...")
                try:
                    with open(req_path, 'r', encoding='utf-8') as f:
                        for line in f:
                            line = line.strip()
                            if line and not line.startswith('#') and not line.startswith('-'):
                                pkg = re.split(r'[=<>!~\[\];]', line)[0].strip()
                                if pkg and not pkg.startswith('git+') and not pkg.startswith('http'):
                                    packages.add(pkg)
                except Exception as e:
                    self.log_message.emit(f"  ⚠ 解析 {req_file} 失败: {e}")
        return packages
    def _parse_pyproject_toml(self):
        packages = set()
        pyproject_path = os.path.join(self.project_dir, 'pyproject.toml')
        if os.path.exists(pyproject_path):
            self.log_message.emit("  解析 pyproject.toml...")
            try:
                with open(pyproject_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                deps_match = re.search(r'dependencies\s*=\s*\[(.*?)\]', content, re.DOTALL)
                if deps_match:
                    deps_str = deps_match.group(1)
                    for match in re.finditer(r'["\']([^"\']+)["\']', deps_str):
                        pkg = re.split(r'[=<>!~\[\];]', match.group(1))[0].strip()
                        if pkg:
                            packages.add(pkg)
                optional_deps = re.findall(r'optional-dependencies\]\s*\n([^[]+)', content)
                for deps_block in optional_deps:
                    for match in re.finditer(r'["\']([^"\']+)["\']', deps_block):
                        pkg = re.split(r'[=<>!~\[\];]', match.group(1))[0].strip()
                        if pkg:
                            packages.add(pkg)
            except Exception as e:
                self.log_message.emit(f"  ⚠ 解析 pyproject.toml 失败: {e}")
        return packages
    def _extract_modules_from_error(self, output_lines):
        full_output = "\n".join(output_lines)
        found_modules = set()
        patterns = [
            r"ModuleNotFoundError: No module named ['\"]([^'\"]+)['\"]",
            r"ImportError: No module named ['\"]([^'\"]+)['\"]",
            r"ImportError: cannot import name ['\"]([^'\"]+)['\"]",
            r"ERROR: Cannot find '([^']+)'",
            r"Cannot find '([^']+)' module",
            r"Module '([^']+)' not found",
        ]
        for pattern in patterns:
            matches = re.findall(pattern, full_output)
            for module in matches:
                top_level = module.split('.')[0]
                if top_level and not top_level.startswith('_'):
                    found_modules.add(top_level)
        return found_modules
    def _is_valid_package_name(self, name):
        if not name or len(name) < 2:
            return False
        if name.startswith('_') or name.startswith('.'):
            return False
        if not re.match(r'^[a-zA-Z][a-zA-Z0-9_\-]*$', name):
            return False
        return True
    def _filter_installable_modules(self, modules, installed):
        normalized_skip = {self._normalize_module_name(m) for m in SKIP_INSTALL_MODULES}
        normalized_stdlib = {self._normalize_module_name(m) for m in STDLIB_MODULES}
        normalized_installed = {self._normalize_module_name(m) for m in installed}
        normalized_local = {self._normalize_module_name(m) for m in self.local_modules}
        result = set()
        for mod in modules:
            norm_mod = self._normalize_module_name(mod)
            if norm_mod in normalized_skip:
                continue
            if norm_mod in normalized_stdlib:
                continue
            if norm_mod in normalized_installed:
                continue
            if norm_mod in normalized_local:
                continue
            if not self._is_valid_package_name(mod):
                continue
            result.add(mod)
        return result
    def _run_deep_probe(self, python_exe, pip_exe):
        self.log_message.emit("  启动深度探测模式 (Deep Probe Mode)...")
        
        # 根据脚本大小自动调整超时时间
        try:
            script_size = os.path.getsize(self.file_path)
            if script_size > 100000:  # 大于100KB
                adjusted_duration = min(10, self.probe_duration + 2)
                self.log_message.emit(f"  检测到较大脚本，探测时长自动延长至 {adjusted_duration} 秒")
            elif script_size > 50000:  # 大于50KB
                adjusted_duration = min(10, self.probe_duration + 1)
                self.log_message.emit(f"  探测时长调整为 {adjusted_duration} 秒")
            else:
                adjusted_duration = self.probe_duration
        except Exception:
            adjusted_duration = self.probe_duration
        
        probe_script_path = os.path.join(self.project_dir, 'probe_runner.py')
        deps_output_path = os.path.join(self.project_dir, 'detected_deps.txt')
        safe_script_path = self.file_path.replace('\\', '\\\\')
        wrapper_code = f"""
import sys, os, atexit, runpy, threading, time
sys.path.insert(0, os.path.dirname(r"{safe_script_path}"))
def dump_modules():
    try:
        with open(r"{deps_output_path}", 'w', encoding='utf-8') as f:
            modules_written = set()
            for name, m in sys.modules.items():
                top_level_name = name.split('.')[0]
                if top_level_name and hasattr(m, '__file__') and m.__file__ and 'site-packages' in m.__file__:
                    if top_level_name not in modules_written:
                        f.write(top_level_name + '\\n')
                        modules_written.add(top_level_name)
    except: pass
atexit.register(dump_modules)
PROBE_TIMEOUT = {adjusted_duration}
def show_notification():
    try:
        import tkinter as tk
        root = tk.Tk()
        root.withdraw()
        popup = tk.Toplevel(root)
        popup.title("智能打包器")
        popup.attributes("-topmost", True)
        popup.resizable(False, False)
        popup.overrideredirect(True)
        msg_template = ("\\n【深度探测模式】\\n\\n"
                        "正在后台试运行您的脚本以查找隐藏依赖。\\n"
                        "您自己的程序窗口可能会短暂弹出，属正常现象。\\n\\n"
                        "!! 请勿进行任何操作 !!\\n\\n"
                        "本提示及您的程序将在 {{time}} 秒后自动关闭。\\n")
        label_frame = tk.Frame(popup, bg='#c62828', padx=3, pady=3)
        label_frame.pack()
        inner_frame = tk.Frame(label_frame, bg='#fffde7', padx=30, pady=20)
        inner_frame.pack()
        label = tk.Label(inner_frame, text=msg_template.format(time=PROBE_TIMEOUT), 
                         justify=tk.CENTER, font=("Microsoft YaHei", 12, "bold"),
                         bg='#fffde7', fg='#d32f2f')
        label.pack()
        popup.update_idletasks()
        x = (popup.winfo_screenwidth() // 2) - (popup.winfo_width() // 2)
        y = (popup.winfo_screenheight() // 2) - (popup.winfo_height() // 2)
        popup.geometry(f'+{{x}}+{{y}}')
        remaining_time = PROBE_TIMEOUT
        def update_countdown():
            nonlocal remaining_time
            if remaining_time > 0:
                label.config(text=msg_template.format(time=remaining_time))
                remaining_time -= 1
                popup.after(1000, update_countdown)
            else:
                try:
                    dump_modules()
                    popup.destroy()
                    root.quit()
                    os._exit(0)
                except:
                    os._exit(0)
        popup.after(100, update_countdown)
        root.mainloop()
    except Exception:
        pass
notification_thread = threading.Thread(target=show_notification, daemon=True)
notification_thread.start()
try:
    runpy.run_path(r"{safe_script_path}", run_name="__main__")
except ImportError:
    raise
except SystemExit:
    pass
except Exception:
    import traceback
    traceback.print_exc()
"""
        try:
            with open(probe_script_path, 'w', encoding='utf-8') as f:
                f.write(wrapper_code)
            detected_modules = set()
            for attempt in range(self.MAX_PROBE_RETRIES):
                if self._is_cancelled:
                    return detected_modules
                try:
                    proc = subprocess.run(
                        [python_exe, probe_script_path],
                        cwd=self.project_dir,
                        stdin=subprocess.DEVNULL,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE,
                        text=True,
                        encoding='utf-8',
                        errors='replace',
                        creationflags=subprocess.CREATE_NO_WINDOW,
                        env=os.environ.copy(),
                        timeout=adjusted_duration + 4
                    )
                    return_code = proc.returncode
                    stderr_content = proc.stderr or ""
                except subprocess.TimeoutExpired as e:
                    self.log_message.emit("  ℹ 探测运行时间结束，收集已发现的依赖...")
                    return_code = 0
                    try:
                        stderr_content = e.stderr.decode('utf-8', errors='replace') if e.stderr else ""
                    except (AttributeError, UnicodeDecodeError):
                        stderr_content = str(e.stderr) if e.stderr else ""
                if os.path.exists(deps_output_path):
                    try:
                        with open(deps_output_path, 'r', encoding='utf-8') as f:
                            lines = f.readlines()
                            new_mods = {x.strip() for x in lines if x.strip()}
                            if new_mods:
                                detected_modules.update(new_mods)
                    except Exception:
                        pass
                if return_code == 0:
                    self.log_message.emit("  ✓ 脚本试运行成功，依赖探测完成。")
                    break
                stderr_lines = stderr_content.strip().split('\n')
                if stderr_content.strip():
                    self.log_message.emit("  探测运行时发生错误:")
                    for line in stderr_lines[-10:]: 
                        if line.strip():
                            self.log_message.emit(f"    {line}")
                missing = self._extract_modules_from_error(stderr_lines)
                if not missing:
                    self.log_message.emit("  ⚠ 脚本运行中断，但未检测到缺失依赖。")
                    break
                self.log_message.emit(f"  探测到缺失依赖: {list(missing)}")
                packages_to_install = []
                for mod in missing:
                    pkg = self.module_to_package_map.get(mod, mod)
                    packages_to_install.append(pkg)
                if packages_to_install:
                    self.log_message.emit(f"  自动修复环境: 安装 {packages_to_install}")
                    if not self._pip_install_with_fallback(pip_exe, packages_to_install, self.project_dir):
                        self.log_message.emit("  ✗ 自动修复失败，停止探测。")
                        break
                else:
                    break
            return detected_modules
        finally:
            if os.path.exists(probe_script_path):
                try:
                    os.remove(probe_script_path)
                except Exception:
                    pass
            if os.path.exists(deps_output_path):
                try:
                    os.remove(deps_output_path)
                except Exception:
                    pass
    def run(self):
        self.log_message.emit("=" * 50)
        self.log_message.emit("【缓存检查】检测是否可复用之前的编译结果...")
        self.log_message.emit("=" * 50)
        temp_deps = set()
        try:
            temp_deps = self._parse_imports_from_file(self.file_path)
            if self.scan_project:
                temp_deps.update(self._scan_project_files())
        except Exception:
            pass
        cached_exe = self.build_cache.check_cache(self.file_path, list(temp_deps))
        if cached_exe:
            self.log_message.emit(f"  ✓ 发现可用缓存: {cached_exe}")
            self.log_message.emit("  脚本未修改且依赖未变化，直接复用编译结果")
            try:
                desktop_dir = None
                try:
                    key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Microsoft\Windows\CurrentVersion\Explorer\Shell Folders')
                    desktop_dir = winreg.QueryValueEx(key, 'Desktop')[0]
                    winreg.CloseKey(key)
                except Exception:
                    pass
                if not desktop_dir or not os.path.isdir(desktop_dir):
                    desktop_dir = os.path.join(os.path.expanduser('~'), 'Desktop')
                if not os.path.isdir(desktop_dir):
                    desktop_dir = os.path.dirname(self.file_path)
                dest_exe = os.path.join(desktop_dir, os.path.basename(cached_exe))
                if os.path.abspath(cached_exe) != os.path.abspath(dest_exe):
                    shutil.copy2(cached_exe, dest_exe)
                    self.log_message.emit(f"  ✓ 已复制到: {dest_exe}")
                if self.icon_path and self.icon_path.lower().endswith('.ico'):
                    self._copy_runtime_icon(self.icon_path, os.path.dirname(dest_exe))
                self.progress_update.emit(100, "缓存复用完成!")
                self.finished.emit(True, dest_exe)
                return
            except Exception as e:
                self.log_message.emit(f"  ⚠ 缓存复用失败: {e}，将重新编译")
        else:
            self.log_message.emit("  未找到可用缓存，将进行完整编译")
        new_includes = []
        self.module_to_package_map = MODULE_TO_PACKAGE.copy()
        for item in self.include_modules:
            if '=' in item:
                parts = item.split('=', 1)
                mod_name = parts[0].strip()
                pkg_name = parts[1].strip()
                if mod_name and pkg_name:
                    self.module_to_package_map[mod_name] = pkg_name
                    new_includes.append(mod_name)
                    self.log_message.emit(f"  ℹ 注册自定义映射: {mod_name} -> {pkg_name}")
            else:
                new_includes.append(item)
        self.include_modules = new_includes
        self.system_python = self._find_system_python()
        if self.system_python:
            if getattr(sys, 'frozen', False) and not self._is_temp_python(self.system_python):
                 self.log_message.emit(f"✓ 检测到系统Python: {self.system_python}")
        else:
            self.log_message.emit("⚠ 未在系统中找到Python，尝试使用本地包部署。")
            self.progress_update.emit(0, "部署Python...")
            new_python_exe = self._install_python()
            if new_python_exe and os.path.exists(new_python_exe):
                self.system_python = new_python_exe
                self.log_message.emit("✓ 本地Python部署成功。")
            else:
                self.log_message.emit("✗ 错误：本地部署Python失败！请检查plugins目录下的Python安装程序是否有效。")
                self.finished.emit(False, "本地部署Python失败")
                return
        self.log_message.emit("")
        self._prepare_build_tools()
        self.log_message.emit("")
        self.log_message.emit("  预检查...")
        has_space, free_mb = self._check_disk_space(self.project_dir)
        if not has_space:
            self.log_message.emit(f"✗ 磁盘空间不足！当前可用: {free_mb:.0f}MB，需要至少: {MIN_DISK_SPACE_MB}MB")
            self.finished.emit(False, f"磁盘空间不足，当前可用: {free_mb:.0f}MB")
            return
        self.log_message.emit(f"  ✓ 磁盘空间充足: {free_mb:.0f}MB 可用")
        content_to_write = None
        if self.add_error_popup:
            self.log_message.emit("  启用错误弹窗功能, 正在准备注入代码...")
            try:
                with open(self.file_path, 'r', encoding='utf-8') as f:
                    original_content = f.read()
                content_to_write = ERROR_POPUP_CODE + "\n\n" + original_content
                self.log_message.emit("  ✓ 错误弹窗代码准备就绪")
            except Exception as e:
                self.log_message.emit(f"  ⚠ 注入错误弹窗代码失败: {e}")
        if content_to_write or contains_non_ascii(self.file_path):
            log_msg = ""
            if contains_non_ascii(self.file_path):
                log_msg += "路径包含中文字符"
            if content_to_write:
                log_msg = (log_msg + " 和 " if log_msg else "") + "代码注入"
            self.log_message.emit(f"  ⚠ 因({log_msg})，自动使用临时英文路径进行编译...")
            temp_parent = os.environ.get('TEMP', 'C:\\Temp')
            path_hash = hashlib.md5(self.file_path.encode('utf-8', errors='ignore')).hexdigest()[:8]
            temp_base = os.path.join(temp_parent, f'nuitka_build_{path_hash}')
            for old_dir in glob(os.path.join(temp_parent, 'nuitka_build_*')):
                if os.path.normpath(old_dir) != os.path.normpath(temp_base):
                    try: shutil.rmtree(old_dir, ignore_errors=True)
                    except Exception: pass            
            if not self.keep_venv and os.path.exists(temp_base):
                try: shutil.rmtree(temp_base, ignore_errors=True)
                except Exception: pass
            os.makedirs(temp_base, exist_ok=True)            
            script_name = os.path.basename(self.file_path)
            basename, ext = os.path.splitext(script_name)
            safe_basename = re.sub(r'[^a-zA-Z0-9_]', '_', basename)
            safe_name = safe_basename + (ext if ext.lower() in ['.py', '.pyw'] else '.py')
            temp_script = os.path.join(temp_base, safe_name)
            try:
                self._copy_project_files(self.project_dir, temp_base)
                if content_to_write:
                    with open(temp_script, 'w', encoding='utf-8') as f:
                        f.write(content_to_write)
                elif not os.path.exists(temp_script):
                    shutil.copy2(self.file_path, temp_script)
            except Exception as e:
                self.finished.emit(False, f"创建临时环境失败: {e}")
                return
            self.original_file_path = self.file_path
            self.original_project_dir = self.project_dir
            self.file_path = temp_script
            self.project_dir = temp_base
            self.use_temp_dir = True
            self.log_message.emit(f"  临时路径: {temp_base}")
        else:
            self.use_temp_dir = False
        script_name = os.path.basename(self.file_path)
        script_basename = re.sub(r'[^a-zA-Z0-9_]', '_', os.path.splitext(script_name)[0])
        if not script_basename: script_basename = "app_build"
        venv_dir = os.path.join(self.project_dir, 'venv')
        desktop_dir = None
        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Microsoft\Windows\CurrentVersion\Explorer\Shell Folders')
            desktop_dir = winreg.QueryValueEx(key, 'Desktop')[0]
            winreg.CloseKey(key)
        except Exception: pass
        if not desktop_dir or not os.path.isdir(desktop_dir):
            desktop_dir = os.path.join(os.path.expanduser('~'), 'Desktop')
        if not os.path.isdir(desktop_dir):
            desktop_dir = self.project_dir
        scripts_dir = os.path.join(venv_dir, 'Scripts')
        python_exe = os.path.join(scripts_dir, 'python.exe')
        pip_exe = os.path.join(scripts_dir, 'pip.exe')
        self.progress_update.emit(0, "准备环境...")
        self.log_message.emit("=" * 50)
        self.log_message.emit("【步骤 1/4】准备隔离环境...")
        self.log_message.emit("=" * 50)
        if self.keep_venv and os.path.exists(venv_dir) and os.path.exists(os.path.join(venv_dir, 'Scripts', 'python.exe')):
             self.log_message.emit("  发现已存在的虚拟环境且勾选了保留，尝试复用...")
        else:
            self.log_message.emit("  创建/重建虚拟环境(venv)...")
            if os.path.exists(venv_dir):
                try: 
                    shutil.rmtree(venv_dir)
                    venv_key = os.path.abspath(venv_dir)
                    if venv_key in self.dep_manager.installed:
                        del self.dep_manager.installed[venv_key]
                        self.dep_manager._save_installed()
                except Exception:
                    subprocess.run(['cmd', '/c', 'rmdir', '/s', '/q', venv_dir], capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)
            if not self._run_command([self.system_python, '-m', 'venv', venv_dir], self.project_dir):
                self.finished.emit(False, "创建虚拟环境失败")
                return
            self.log_message.emit("✓ 虚拟环境创建成功")
        self.log_message.emit("")
        self.log_message.emit("=" * 50)
        self.log_message.emit("【步骤 2/4】安装Nuitka编译器及工具...")
        self.log_message.emit("=" * 50)
        self.progress_update.emit(10, "安装核心工具...")
        self._run_command([python_exe, '-m', 'pip', 'install', '--upgrade', 'pip'], self.project_dir)
        build_tools = ['setuptools', 'wheel']
        if not self._pip_install_with_fallback(pip_exe, build_tools, self.project_dir):
            self.finished.emit(False, "安装构建工具(setuptools, wheel)失败")
            return
        self.log_message.emit("  安装 Nuitka...")
        nuitka_installed = False
        if self.local_nuitka_source and os.path.exists(self.local_nuitka_source):
             self.log_message.emit(f"  正在安装本地 Nuitka: {os.path.basename(self.local_nuitka_source)}")
             if self._run_command([pip_exe, 'install', self.local_nuitka_source], self.project_dir):
                 nuitka_installed = True
                 self.log_message.emit("  ✓ Nuitka 本地安装成功")
             else:
                 self.log_message.emit("  ✗ Nuitka 本地安装失败，将尝试网络安装")
        if not nuitka_installed:
             self.log_message.emit("  正在尝试网络/缓存安装 Nuitka...")
             core_packages = ['nuitka', 'ordered-set', 'zstandard', 'Pillow']
             if not self._pip_install_with_fallback(pip_exe, core_packages, self.project_dir):
                 self.finished.emit(False, "安装Nuitka编译器失败")
                 return
        else:
             extra_core = ['ordered-set', 'zstandard', 'Pillow']
             self._pip_install_with_fallback(pip_exe, extra_core, self.project_dir)
        self.log_message.emit("✓ Nuitka编译器安装成功")
        self.progress_update.emit(30, "分析项目依赖...")
        ico_path = None
        if self.icon_path and os.path.exists(self.icon_path):
            self.log_message.emit("")
            self.log_message.emit("  处理图标文件...")
            if self.icon_path.lower().endswith('.ico'):
                ico_path = self.icon_path
                self.log_message.emit(f"  ✓ 使用ICO图标: {os.path.basename(ico_path)}")
            else:
                ico_path = os.path.join(self.project_dir, '_temp_icon.ico')
                convert_script = f'''
import sys
from PIL import Image
try:
    img = Image.open(r"{self.icon_path}")
    if img.mode != 'RGBA':
        img = img.convert('RGBA')
    sizes = [(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)]
    img.save(r"{ico_path}", format='ICO', sizes=sizes)
    print("OK")
except Exception as e:
    print(f"FAIL: {{e}}")
    sys.exit(1)
'''
                convert_script_path = os.path.join(self.project_dir, '_convert_icon.py')
                try:
                    with open(convert_script_path, 'w', encoding='utf-8') as f:
                        f.write(convert_script)
                    if self._run_command([python_exe, convert_script_path], self.project_dir):
                        self.log_message.emit(f"  ✓ 图标转换成功")
                    else:
                        self.log_message.emit("  ⚠ 图标转换失败，将不使用图标")
                        ico_path = None
                finally:
                    if os.path.exists(convert_script_path):
                        try:
                            os.remove(convert_script_path)
                        except Exception:
                            pass
        self.log_message.emit("")
        self.log_message.emit("=" * 50)
        self.log_message.emit("【步骤 3/4】分析并安装项目依赖...")
        self.log_message.emit("=" * 50)
        self._populate_local_modules()
        project_imports_result = set()
        installed_modules = set()
        self.log_message.emit("  解析主脚本依赖...")
        main_script_imports = self._parse_imports_from_file(self.file_path)
        self.log_message.emit(f"  主脚本依赖: {list(main_script_imports) if main_script_imports else '无'}")
        parsed_imports = main_script_imports.copy()
        if self.scan_project:
            self.log_message.emit("  递归扫描项目其他文件...")
            project_imports_result = self._scan_project_files()
            self.log_message.emit(f"  项目其他依赖: {list(project_imports_result) if project_imports_result else '无'}")
            parsed_imports.update(project_imports_result)
        req_packages = self._parse_requirements_txt()
        if req_packages:
            self.log_message.emit(f"  从requirements.txt发现: {list(req_packages)}")
            parsed_imports.update(req_packages)
        pyproject_packages = self._parse_pyproject_toml()
        if pyproject_packages:
            self.log_message.emit(f"  从pyproject.toml发现: {list(pyproject_packages)}")
            parsed_imports.update(pyproject_packages)
        for hidden_mod in HIDDEN_IMPORTS:
            if hidden_mod:
                parsed_imports.add(hidden_mod.split('.')[0])
        if parsed_imports:
            filtered_imports = self._filter_installable_modules(parsed_imports, installed_modules)
            if self.exclude_modules:
                normalized_excludes = {self._normalize_module_name(m) for m in self.exclude_modules}
                self.log_message.emit(f"  根据用户设置，从安装列表中排除: {list(self.exclude_modules)}")
                original_count = len(filtered_imports)
                filtered_imports = {
                    mod for mod in filtered_imports
                    if self._normalize_module_name(mod) not in normalized_excludes
                }
                if len(filtered_imports) < original_count:
                    self.log_message.emit("  ✓ 排除操作已生效")
            if filtered_imports:
                packages_to_install = []
                for mod in filtered_imports:
                    pkg = self.module_to_package_map.get(mod, mod)
                    packages_to_install.append(pkg)
                    installed_modules.add(self._normalize_module_name(mod))
                if self.include_modules:
                    self.log_message.emit(f"  根据用户设置，添加额外包到安装列表: {self.include_modules}")
                    for mod in self.include_modules:
                        pkg = self.module_to_package_map.get(mod, mod)
                        packages_to_install.append(pkg)
                unique_packages = sorted(list(set(packages_to_install)))
                self.log_message.emit(f"  安装基础依赖包: {unique_packages}")
                if not self._pip_install_with_fallback(pip_exe, unique_packages, self.project_dir):
                    self.log_message.emit("  ✗ 基础依赖包安装失败。打包过程终止。")
                    self.finished.emit(False, "安装项目依赖失败，请检查网络或依赖项名称")
                    return
        deep_probed_modules = self._run_deep_probe(python_exe, pip_exe)
        if deep_probed_modules:
            module_list_str = ", ".join(sorted(list(deep_probed_modules)))
            self.log_message.emit(f"  深度探测发现模块: 共{len(deep_probed_modules)} 个，分别为：{module_list_str}")
            for mod in deep_probed_modules:
                installed_modules.add(self._normalize_module_name(mod))
        self.log_message.emit("✓ 项目依赖安装及探测完成")
        self.progress_update.emit(50, "Nuitka编译中...")
        self.log_message.emit("")
        self.log_message.emit("=" * 50)
        self.log_message.emit("【步骤 4/4】Nuitka编译构建可执行文件...")
        self.log_message.emit("=" * 50)
        if self._is_cancelled:
            self.finished.emit(False, "用户取消")
            return
        all_modules = installed_modules | parsed_imports | deep_probed_modules
        normalized_all = {self._normalize_module_name(m) for m in all_modules}
        static_imports = self._parse_imports_regex(self.file_path)
        if self.scan_project:
             static_imports.update(project_imports_result)
        normalized_static = {self._normalize_module_name(m) for m in static_imports}
        supported_nuitka_plugins = self._get_supported_nuitka_plugins(python_exe)
        is_gui_app = bool(normalized_all & GUI_FRAMEWORKS)
        cpu_count = os.cpu_count() or 2
        safe_jobs = max(1, min(8, cpu_count))
        nuitka_command = [
            python_exe, '-m', 'nuitka',
            '--standalone',
            '--onefile',
        ]
        if shutil.which("gcc"):
            self.log_message.emit("  ✓ 检测到 GCC 环境 (使用 PATH 中优先的本地编译器)")
        else:
            self.log_message.emit("  ⚠ 未检测到 GCC (由 Nuitka 自动选择编译器)")
        nuitka_command.extend([
            f'--jobs={safe_jobs}',
            '--assume-yes-for-downloads',
            '--show-progress',
            '--show-scons',
            f'--output-dir={self.project_dir}',
            f'--output-filename={script_basename}.exe',
        ])
        if self.use_lto:
            nuitka_command.append('--lto=yes')
            self.log_message.emit("  启用LTO链接优化")
        if self.python_optimize:
            nuitka_command.append('--python-flag=no_docstrings')
            nuitka_command.append('--python-flag=no_asserts')
            self.log_message.emit("  启用Python优化标志")
        all_excludes = list(EXCLUDE_FROM_BUILD)
        uses_tkinter = bool(normalized_static & {'tkinter', 'tkinterdnd2', 'ttkbootstrap', 'customtkinter'})
        if not uses_tkinter and is_gui_app:
            all_excludes.append('tkinter')
        if self.exclude_modules:
            all_excludes.extend(self.exclude_modules)
        for exclude_mod in set(all_excludes):
            nuitka_command.append(f'--nofollow-import-to={exclude_mod}')
        for hidden_mod in HIDDEN_IMPORTS:
            nuitka_command.append(f'--include-module={hidden_mod}')
        if self.include_modules:
            self.log_message.emit(f"  添加模块: {self.include_modules}")
            for include_mod in self.include_modules:
                nuitka_command.append(f'--include-module={include_mod}')
        enabled_plugins = set()
        skipped_plugins = set()
        if self.use_antibloat:
            self.log_message.emit("  启用 Anti-Bloat 插件")
            enabled_plugins.add('anti-bloat')
        uses_tkinter_libs = {'tkinter', 'tkinterdnd2', 'ttkbootstrap', 'customtkinter'}
        if normalized_static & uses_tkinter_libs:
            self.log_message.emit("  检测到Tkinter使用，自动启用tk-inter插件。")
            enabled_plugins.add('tk-inter')
        for mod, plugin in MODULE_TO_PLUGIN.items():
            if self._normalize_module_name(mod) in normalized_all:
                if plugin in supported_nuitka_plugins:
                    enabled_plugins.add(plugin)
                else:
                    skipped_plugins.add(plugin)
        if enabled_plugins:
            self.log_message.emit(f"  自动启用插件: {list(enabled_plugins)}")
            for plugin in enabled_plugins:
                nuitka_command.append(f'--enable-plugin={plugin}')
        if skipped_plugins:
            skipped_plugins_str = ', '.join(sorted(skipped_plugins))
            self.log_message.emit(f"  ℹ 已跳过当前 Nuitka 不支持的插件名: {skipped_plugins_str}")
        if self.use_pyqt_widgets_trim:
            if 'pyqt5' in normalized_all:
                self.log_message.emit("  启用 PyQt5 Widgets 极限瘦身")
                self.log_message.emit("  仅保留 Widgets 常用组件，移除 QML/Quick/多媒体/打印/多余图片格式支持")
                for dll_pattern in PYQT5_WIDGETS_TRIM_DLLS:
                    nuitka_command.append(f'--noinclude-dlls={dll_pattern}')
            else:
                self.log_message.emit("  ⚠ 未检测到 PyQt5，已跳过 Qt瘦身选项")
        for pkg in PACKAGES_NEEDING_DATA:
            if self._normalize_module_name(pkg) in normalized_all:
                nuitka_command.append(f'--include-package-data={pkg}')
                self.log_message.emit(f"  自动包含数据文件: {pkg}")
        if self.use_upx:
            self.log_message.emit("  启用UPX压缩插件")
            nuitka_command.append('--enable-plugin=upx')
            nuitka_command.append('--onefile-no-compression')
            self.log_message.emit("  禁用Nuitka内置压缩 (避免双重压缩)")
        if self.hide_console or is_gui_app:
            self.log_message.emit("  关闭控制台窗口")
            nuitka_command.append('--windows-console-mode=disable')
        else:
            nuitka_command.append('--windows-console-mode=force')
        if ico_path and os.path.exists(ico_path):
            nuitka_command.append(f'--windows-icon-from-ico={ico_path}')
            self.log_message.emit(f"  设置EXE程序图标: {os.path.basename(ico_path)}")
            self.log_message.emit("  ℹ 运行时 icon.ico 将在打包完成后复制到输出目录")
        if self.additional_files:
            self.log_message.emit(f"  添加附加文件: {len(self.additional_files)} 个")
            for file_path in self.additional_files:
                if os.path.exists(file_path):
                    basename = os.path.basename(file_path)
                    if os.path.isfile(file_path):
                        nuitka_command.append(f'--include-data-files={file_path}={basename}')
                        self.log_message.emit(f"    + 文件: {basename}")
                    elif os.path.isdir(file_path):
                        nuitka_command.append(f'--include-data-dir={file_path}={basename}')
                        self.log_message.emit(f"    + 文件夹: {basename}")
        win32_modules = {'win32api', 'win32gui', 'win32con', 'win32process', 'win32event', 
                         'win32file', 'win32pipe', 'win32security', 'win32com', 'pywintypes', 'pythoncom'}
        if normalized_all & win32_modules:
            self.log_message.emit("  检测到pywin32依赖，添加特殊处理...")
            pywin32_system32 = None
            try:
                cmd = [python_exe, '-c', "import win32api, os; print(os.path.abspath(os.path.join(os.path.dirname(win32api.__file__), '..', 'pywin32_system32')))"]
                pywin32_dll_path_bytes = subprocess.check_output(cmd, stderr=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW)
                pywin32_system32 = pywin32_dll_path_bytes.decode('utf-8').strip()
            except Exception as e:
                self.log_message.emit(f"    ⚠ 自动探测pywin32 DLL路径失败: {e}")
            if pywin32_system32 and os.path.isdir(pywin32_system32):
                self.log_message.emit(f"    ✓ 成功探测pywin32 DLL目录: {pywin32_system32}")
                nuitka_command.append(f'--include-data-dir={pywin32_system32}=pywin32_system32')
            else:
                self.log_message.emit("    ⚠ 未找到pywin32_system32目录，若程序运行报错请手动添加。")
            for mod in ['win32api', 'win32gui', 'win32con', 'pywintypes', 'pythoncom']:
                nuitka_command.append(f'--include-module={mod}')
        if 'pynput' in normalized_all:
            self.log_message.emit("  检测到pynput依赖，添加隐藏导入...")
            nuitka_command.append('--include-module=pynput.keyboard._win32')
            nuitka_command.append('--include-module=pynput.mouse._win32')
        nuitka_command.append(self.file_path)
        nuitka_output = []
        self.log_message.emit("")
        self.log_message.emit("  开始Nuitka编译（此过程可能需要较长时间）...")
        self.detected_modules_count = len(installed_modules)
        base_time = 60
        file_factor = max(1, self.project_files_count) * 3
        module_factor = max(1, self.detected_modules_count) * 5
        lto_factor = 1.8 if self.use_lto else 1.0
        upx_factor = 1.2 if self.use_upx else 1.0
        self.estimated_compile_seconds = int((base_time + file_factor + module_factor) * lto_factor * upx_factor)
        self.estimated_compile_seconds = max(60, min(1800, self.estimated_compile_seconds))
        self.log_message.emit(f"  预估编译时间: {self.estimated_compile_seconds // 60}分{self.estimated_compile_seconds % 60}秒")
        self.compile_start_time = time.time()
        self.last_progress_value = 50
        progress_state = {
            'total_passes': 9,
            'current_pass': 0,
            'pass_weights': {
                1: 0.05, 2: 0.08, 3: 0.12, 4: 0.15, 5: 0.18,
                6: 0.15, 7: 0.12, 8: 0.10, 9: 0.05
            },
            'completed_weight': 0.0
        }
        def nuitka_progress_handler(line):
            pass_match = re.search(r'Pass (\d+)/(\d+)', line)
            if pass_match:
                new_pass = int(pass_match.group(1))
                total = int(pass_match.group(2))
                progress_state['total_passes'] = total
                if new_pass > progress_state['current_pass']:
                    for p in range(progress_state['current_pass'] + 1, new_pass):
                        if p <= total:
                            w = progress_state['pass_weights'].get(p, 1.0 / total)
                            progress_state['completed_weight'] += w
                    progress_state['current_pass'] = new_pass
            progress_match = re.search(r'Nuitka-Progress: .*?(\d{1,3})%', line)
            time_elapsed = time.time() - self.compile_start_time if self.compile_start_time else 0
            time_progress = min(0.95, time_elapsed / self.estimated_compile_seconds) if self.estimated_compile_seconds > 0 else 0
            nuitka_progress = 0.0
            if progress_match:
                nuitka_percent = int(progress_match.group(1))
                total_passes = progress_state['total_passes']
                current_pass = progress_state['current_pass']
                current_weight = progress_state['pass_weights'].get(current_pass, 1.0 / total_passes)
                pass_contribution = current_weight * (nuitka_percent / 100.0)
                nuitka_progress = progress_state['completed_weight'] + pass_contribution
                nuitka_progress = min(0.98, nuitka_progress)
            else:
                nuitka_progress = progress_state['completed_weight']
            if nuitka_progress > 0.1:
                combined_progress = nuitka_progress * 0.7 + time_progress * 0.3
            else:
                combined_progress = time_progress * 0.4 + nuitka_progress * 0.6
            combined_progress = min(0.98, combined_progress)
            target_progress = 50 + int(combined_progress * 45)
            if target_progress > self.last_progress_value:
                step = max(1, min(3, target_progress - self.last_progress_value))
                self.last_progress_value = min(target_progress, self.last_progress_value + step)
            app_progress = self.last_progress_value
            current_pass = progress_state['current_pass']
            total_passes = progress_state['total_passes']
            if progress_match:
                nuitka_percent = int(progress_match.group(1))
                status_text = f"编译: Pass {current_pass}/{total_passes} ({nuitka_percent}%)"
            else:
                elapsed_min = int(time_elapsed) // 60
                elapsed_sec = int(time_elapsed) % 60
                status_text = f"编译中... {elapsed_min}:{elapsed_sec:02d}"
            self.progress_update.emit(app_progress, status_text)
        if not self._run_command(nuitka_command, self.project_dir, output_capture_list=nuitka_output, timeout=3600, progress_callback=nuitka_progress_handler):
            self.log_message.emit("")
            self.log_message.emit("=" * 50)
            self.log_message.emit("【自动诊断】分析编译失败原因...")
            self.log_message.emit("=" * 50)
            full_output = "\n".join(nuitka_output)
            diagnosed = False
            for error_pattern, diagnosis in ERROR_DIAGNOSTICS.items():
                if error_pattern in full_output:
                    diagnosed = True
                    self.log_message.emit(f"  ✓ 识别到错误: {diagnosis['reason']}")
                    if diagnosis.get('brief'):
                        self.log_message.emit(f"  人话: {diagnosis['brief']}")
                    if diagnosis.get('quick_fix'):
                        self.log_message.emit(f"  先处理: {diagnosis['quick_fix']}")
                    self.log_message.emit("  建议解决方案:")
                    for solution in diagnosis['solutions']:
                        self.log_message.emit(f"    {solution}")
                    self.log_message.emit("")
            if not diagnosed:
                self.log_message.emit("  未能自动识别错误类型，请查看详细日志")
            self.log_message.emit("=" * 50)
            self.log_message.emit("")
            missing = self._extract_modules_from_error(nuitka_output)
            if missing:
                self.log_message.emit(f"  发现缺失模块: {list(missing)}")
                packages_to_install = []
                for mod in missing:
                    if self._normalize_module_name(mod) not in installed_modules:
                        pkg = self.module_to_package_map.get(mod, mod)
                        packages_to_install.append(pkg)
                        installed_modules.add(self._normalize_module_name(mod))
                if packages_to_install:
                    unique_packages = sorted(list(set(packages_to_install)))
                    self.log_message.emit(f"  安装缺失依赖: {unique_packages}")
                    self._pip_install_with_fallback(pip_exe, unique_packages, self.project_dir)
                    self.log_message.emit("  重新尝试编译...")
                    if not self._run_command(nuitka_command, self.project_dir, timeout=3600):
                        self.finished.emit(False, "Nuitka编译失败，请查看日志和诊断建议")
                        return
                else:
                    self.finished.emit(False, "Nuitka编译失败，请查看日志和诊断建议")
                    return
            else:
                self.finished.emit(False, "Nuitka编译失败，请查看日志和诊断建议")
                return
        for smooth_val in range(self.last_progress_value, 96, 2):
            self.progress_update.emit(smooth_val, "编译完成，整理中...")
            time.sleep(0.05)
        self.progress_update.emit(95, "整理输出文件...")
        self.log_message.emit("")
        self.log_message.emit("  整理输出文件...")
        try:
            exe_name = f'{script_basename}.exe'
            src_exe_path = os.path.join(self.project_dir, exe_name)
            if hasattr(self, 'use_temp_dir') and self.use_temp_dir:
                original_basename = os.path.splitext(os.path.basename(self.original_file_path))[0]
            else:
                original_basename = script_basename
            if not os.path.exists(src_exe_path):
                dist_dir = os.path.join(self.project_dir, f'{script_basename}.dist')
                if os.path.isdir(dist_dir):
                    src_exe_path = os.path.join(dist_dir, exe_name)
            if not os.path.exists(src_exe_path):
                build_dir = os.path.join(self.project_dir, f'{script_basename}.build')
                if os.path.isdir(build_dir):
                    exe_files = glob(os.path.join(build_dir, '**', exe_name), recursive=True)
                    if exe_files:
                        src_exe_path = exe_files[0]
            if not os.path.exists(src_exe_path):
                exe_pattern = os.path.join(self.project_dir, f'{script_basename}*')
                exe_files = [f for f in glob(exe_pattern) if f.endswith('.exe') or (not f.endswith('.py') and os.path.isfile(f) and os.access(f, os.X_OK))]
                if exe_files:
                    src_exe_path = exe_files[0]
                    exe_name = os.path.basename(src_exe_path)
                else:
                    self.finished.emit(False, "找不到生成的可执行文件")
                    return
            if hasattr(self, 'use_temp_dir') and self.use_temp_dir:
                final_exe_name = f'{original_basename}.exe'
                dest_exe_path = os.path.join(desktop_dir, final_exe_name)
            else:
                dest_exe_path = os.path.join(desktop_dir, exe_name)
            src_normalized = os.path.normpath(os.path.abspath(src_exe_path))
            dest_normalized = os.path.normpath(os.path.abspath(dest_exe_path))
            if src_normalized == dest_normalized:
                self.log_message.emit(f"  文件已在目标位置: {dest_exe_path}")
            else:
                if os.path.exists(dest_exe_path):
                    self.log_message.emit(f"  覆盖已存在的文件: {exe_name}")
                    os.remove(dest_exe_path)
                shutil.move(src_exe_path, dest_exe_path)
            if ico_path and os.path.exists(ico_path):
                self._copy_runtime_icon(ico_path, os.path.dirname(dest_exe_path))
            self.log_message.emit("  清理临时文件...")
            build_dir = os.path.join(self.project_dir, f'{script_basename}.build')
            if os.path.exists(build_dir):
                try:
                    shutil.rmtree(build_dir, ignore_errors=True)
                except Exception:
                    pass
            dist_dir = os.path.join(self.project_dir, f'{script_basename}.dist')
            if os.path.exists(dist_dir):
                try:
                    shutil.rmtree(dist_dir, ignore_errors=True)
                except Exception:
                    pass
            onefile_build_dir = os.path.join(self.project_dir, f'{script_basename}.onefile-build')
            if os.path.exists(onefile_build_dir):
                try:
                    shutil.rmtree(onefile_build_dir, ignore_errors=True)
                except Exception:
                    pass
            temp_ico = os.path.join(self.project_dir, '_temp_icon.ico')
            if os.path.exists(temp_ico):
                try:
                    os.remove(temp_ico)
                except Exception:
                    pass
            temp_root = os.path.join(self.base_tool_dir, 'Temp')
            if not self.keep_venv:
                self.log_message.emit("  清理虚拟环境及解压的临时文件...")
                ccache_dir = os.path.join(temp_root, 'ccache')
                if os.path.exists(temp_root):
                    for item in os.listdir(temp_root):
                        item_path = os.path.join(temp_root, item)
                        if os.path.normcase(item_path) != os.path.normcase(ccache_dir):
                            try:
                                if os.path.isdir(item_path):
                                    shutil.rmtree(item_path, ignore_errors=True)
                                else:
                                    os.remove(item_path)
                            except Exception:
                                pass
                    self.log_message.emit("  ℹ 已保留ccache缓存目录以加速后续打包")
                if os.path.isdir(venv_dir):
                    shutil.rmtree(venv_dir, ignore_errors=True)
            else:
                self.log_message.emit("  保留虚拟环境及解压的工具文件")
                if os.path.exists(temp_root):
                    self.log_message.emit(f"    - 工具Temp目录: {temp_root}")
                if os.path.isdir(venv_dir):
                    self.log_message.emit(f"    - 项目Venv目录: {venv_dir}")
            if hasattr(self, 'use_temp_dir') and self.use_temp_dir:
                if not self.keep_venv:
                    self.log_message.emit("  清理临时编译目录...")
                    try:
                        shutil.rmtree(self.project_dir, ignore_errors=True)
                    except Exception:
                        pass
                else:
                    self.log_message.emit(f"  已保留临时编译环境(位于Temp): {self.project_dir}")
            self.progress_update.emit(100, "打包完成!")
            try:
                all_deps = list(installed_modules | parsed_imports | deep_probed_modules)
                self.build_cache.save_build(self.file_path, all_deps, dest_exe_path)
                self.log_message.emit("  ✓ 编译结果已缓存，下次打包可快速复用")
            except Exception as e:
                self.log_message.emit(f"  ⚠ 缓存保存失败: {e}")
            self.log_message.emit("")
            self.log_message.emit("=" * 50)
            self.log_message.emit(f"✓ Nuitka编译成功！")
            self.log_message.emit(f"  输出文件: {dest_exe_path}")
            self.log_message.emit("=" * 50)
            self.finished.emit(True, dest_exe_path)
        except Exception as e:
            self.log_message.emit(f"✗ 文件处理失败: {e}")
            self.finished.emit(False, f"文件处理失败: {e}")
class App(QMainWindow):
    def s(self, value):
        return int(value * self.scale_factor)
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Nuitka智能打包 by Fish')
        self.settings = QSettings('SmartPackager', 'MainWindow')
        screen = QApplication.primaryScreen()
        dpi = screen.physicalDotsPerInch() if screen else 96
        self.scale_factor = max(1.0, dpi / 96.0)
        self.base_font_size = 7
        base_font_family = "Microsoft YaHei UI"
        s = self.s
        self.setFont(QFont(base_font_family, self.base_font_size))
        saved_geometry = self.settings.value('geometry')
        if saved_geometry:
            self.restoreGeometry(saved_geometry)
        else:
            primary_screen = QApplication.primaryScreen()
            if primary_screen:
                screen_geometry = primary_screen.availableGeometry()
            else:
                screen_geometry = QRect(0, 0, 500, 850)
            width = min(s(800), screen_geometry.width() - s(50))
            height = min(s(850), screen_geometry.height() - s(100))
            self.resize(width, height)
            self.move(s(300), s(200))
        self.setAcceptDrops(True)
        self.setStyleSheet(f'''
           QMainWindow, QWidget {{
                background-color: #ffffff;
                font-family: '{base_font_family}', 'Microsoft YaHei', 'Segoe UI', sans-serif;
           }}
           QCheckBox, QLabel {{
                font-size: {self.base_font_size}pt;
                color: #333333;
            }}
            QCheckBox {{
                spacing: {s(5)}px;
                min-height: {s(14)}px;
            }}
            QCheckBox::indicator {{
                width: {s(10)}px;
                height: {s(10)}px;
                subcontrol-position: left center;
                margin-top: 1px;
            }}
            QListWidget {{
                font-size: {self.base_font_size}pt;
                border: 1px solid #cccccc;
                border-radius: {s(3)}px;
                background-color: #ffffff;
                outline: none;
            }}
            QListWidget::item {{
                padding: {s(3)}px;
            }}
            QListWidget::item:selected {{
                background-color: #e3f2fd;
                color: #1976d2;
            }}
            QLineEdit {{
                font-size: {self.base_font_size}pt;
                padding: {s(4)}px;
                border: 1px solid #cccccc;
                border-radius: {s(3)}px;
                background-color: #ffffff;
            }}
            QLineEdit:focus {{
                border: 1px solid #007acc;
            }}
        ''')
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout(self.central_widget)
        self.layout.setSpacing(s(6)) 
        self.layout.setContentsMargins(s(15), s(15), s(15), s(15))
        self.group_io = QGroupBox("打包选项")
        self.group_io.setStyleSheet(f"QGroupBox {{font-size: 7pt;border: 1px solid #2196f3;  border-radius: {s(3)}px; margin-top: {s(5)}px; padding-top: {s(5)}px; }} QGroupBox::title {{ subcontrol-origin: margin; subcontrol-position: top left; left: {s(8)}px; padding: 0 2px; }}")
        self.top_grid_layout = QGridLayout(self.group_io)
        self.top_grid_layout.setSpacing(s(8))
        self.top_grid_layout.setColumnStretch(0, 1)
        self.script_input = QLineEdit(self)
        self.script_input.setReadOnly(True)
        self.script_input.setPlaceholderText('将脚本路径放到此处(支持拖拽多个文件)')
        self.script_btn = QPushButton('选择', self)
        self.script_btn.setStyleSheet(f'''
            QPushButton {{
                color: white; border: none;
                border-radius: {s(3)}px; padding: {s(4)}px;
                font-size: 7pt; font-family: '{base_font_family}';
                min-width: {s(22)}px;
                background-color: #4caf50;
            }}
            QPushButton:hover {{ background-color: #43a047; }}
            QPushButton:pressed {{ background-color: #388e3c; }}
        ''')
        self.script_btn.clicked.connect(self.select_script)
        self.icon_input = QLineEdit(self)
        self.icon_input.setReadOnly(True)
        self.icon_input.setPlaceholderText('将图标文件路径放到此处(支持拖拽)')
        self.icon_btn = QPushButton('浏览', self)
        self.icon_btn.setStyleSheet(f'''
            QPushButton {{
                color: white; border: none;
                border-radius: {s(3)}px; padding: {s(4)}px;
                font-size: 7pt; font-family: '{base_font_family}';
                min-width: {s(22)}px;
                background-color: #2196f3;
            }}
            QPushButton:hover {{ background-color: #1976d2; }}
            QPushButton:pressed {{ background-color: #1565c0; }}
        ''')
        self.icon_btn.clicked.connect(self.select_icon)
        self.top_grid_layout.addWidget(self.script_input, 0, 0)
        self.top_grid_layout.addWidget(self.script_btn, 0, 1)
        self.top_grid_layout.addWidget(self.icon_input, 1, 0)
        self.top_grid_layout.addWidget(self.icon_btn, 1, 1)
        self.additional_list = QListWidget(self)
        self.additional_list.setMinimumHeight(s(72))
        self.additional_list.setMaximumHeight(s(72))
        self.group_files = QGroupBox("外部资源")
        self.group_files.setStyleSheet(f"QGroupBox {{font-size: 7pt;border: 1px solid #2196f3; border-radius: {s(3)}px; margin-top: {s(5)}px; padding-top: {s(5)}px;}} QGroupBox::title {{ subcontrol-origin: margin; subcontrol-position: top left; left: {s(8)}px; padding: 0 2px; }}")
        self.additional_container = QHBoxLayout(self.group_files)
        self.additional_container.setSpacing(s(5))
        self.additional_container.addWidget(self.additional_list)
        self.additional_btn_layout = QVBoxLayout()
        self.additional_btn_layout.setSpacing(s(5))
        self.additional_btn_layout.setContentsMargins(0, 0, 0, 0)
        self.add_file_btn = QPushButton('📄', self)
        self.add_file_btn.setToolTip("添加文件")
        self.add_file_btn.setStyleSheet(f'''
            QPushButton {{
                color: white; border: none;
                border-radius: {s(3)}px; padding: {s(4)}px;
                font-size: 7pt; font-family: '{base_font_family}';
                min-width: {s(22)}px;
                background-color: #e91e63;
            }}
            QPushButton:hover {{ background-color: #d81b60; }}
            QPushButton:pressed {{ background-color: #c2185b; }}
        ''')
        self.add_file_btn.clicked.connect(self.add_additional_file)
        self.add_folder_btn = QPushButton('📂', self)
        self.add_folder_btn.setToolTip("添加文件夹")
        self.add_folder_btn.setStyleSheet(f'''
            QPushButton {{
                color: white; border: none;
                border-radius: {s(3)}px; padding: {s(4)}px;
                font-size: 7pt; font-family: '{base_font_family}';
                min-width: {s(22)}px;
                background-color: #ff9800;
            }}
            QPushButton:hover {{ background-color: #f57c00; }}
            QPushButton:pressed {{ background-color: #e65100; }}
        ''')
        self.add_folder_btn.clicked.connect(self.add_additional_folder)
        self.remove_additional_btn = QPushButton('❌️', self)
        self.remove_additional_btn.setStyleSheet(f'''
            QPushButton {{
                color: #f44336; border: 1px solid #e0e0e0;
                border-radius: {s(3)}px; padding: {s(4)}px;
                font-size: 7pt; font-family: '{base_font_family}';
                min-width: {s(22)}px;
                background-color: #eeeeee;
            }}
            QPushButton:hover {{ background-color: #e0e0e0; }}
            QPushButton:pressed {{ background-color: #bdbdbd; }}
        ''')
        self.remove_additional_btn.clicked.connect(self.remove_additional_item)
        self.additional_btn_layout.addWidget(self.add_file_btn)
        self.additional_btn_layout.addWidget(self.add_folder_btn)
        self.additional_btn_layout.addWidget(self.remove_additional_btn)
        self.additional_btn_layout.addStretch()
        self.additional_container.addLayout(self.additional_btn_layout)
        self.include_input = QLineEdit(self)
        self.include_input.setPlaceholderText('导入模块：模块=安装包名，例如: execjs=PyExecJS, _hidden_import')
        self.include_input.setStyleSheet(f'border: 1px solid #ffd700; border-radius: {self.s(3)}px; padding: {self.s(4)}px; background-color: #ffffff;')
        self.exclude_input = QLineEdit(self)
        self.exclude_input.setPlaceholderText('排除模块：用逗号分隔，例如: numpy,pandas,scipy')
        self.exclude_input.setStyleSheet(f'border: 1px solid #ff1744; border-radius: {self.s(3)}px; padding: {self.s(4)}px; background-color: #ffffff;')
        self.group_options = QGroupBox("打包配置")
        self.group_options.setStyleSheet(f"QGroupBox {{ font-size: 7pt;border: 1px solid #2196f3; border-radius: {s(3)}px; margin-top: {s(5)}px; padding-top: {s(5)}px;}} QGroupBox::title {{ subcontrol-origin: margin; subcontrol-position: top left; left: {s(8)}px; padding: 0 3px; }}")
        self.options_grid = QGridLayout(self.group_options)
        self.options_grid.setSpacing(s(10))
        self.use_upx_checkbox = QCheckBox('UPX压缩', self)
        self.use_upx_checkbox.setChecked(True)
        self.use_upx_checkbox.setToolTip("使用UPX工具对最终的EXE文件进行压缩，可以显著减小文件体积，\n但可能增加启动时间和被杀毒软件误报的风险。")
        self.hide_console_checkbox = QCheckBox('隐控制台', self)
        self.hide_console_checkbox.setChecked(True)
        self.hide_console_checkbox.setToolTip("隐藏程序运行时弹出的黑色CMD控制台窗口。\n通常GUI程序需要勾选，而命令行工具则不勾选。")
        self.python_opt_checkbox = QCheckBox('删字节码', self)
        self.python_opt_checkbox.setChecked(True)
        self.python_opt_checkbox.setToolTip("Nuitka优化选项：移除Python字节码中的文档字符串和断言，\n可以略微减小体积和提升性能。强烈建议勾选。")
        self.use_antibloat_checkbox = QCheckBox('Anti-Bloat', self)
        self.use_antibloat_checkbox.setChecked(True)
        self.use_antibloat_checkbox.setToolTip("Nuitka的实验性插件，尝试移除不必要的标准库模块（如tkinter, smtplib等）以减小体积。\n对GUI程序尤其有效。")
        self.pyqt_trim_checkbox = QCheckBox('Qt瘦身', self)
        self.pyqt_trim_checkbox.setChecked(False)
        self.pyqt_trim_checkbox.setToolTip("仅适用于纯 PyQt5 Widgets 桌面程序。\n点击时会自动自检，只有通过后才会保持勾选。\n会移除 QML/Quick/多媒体/打印/多余平台与图片插件，通常能显著减小体积。若程序用到 QtNetwork、QtSvg、QtMultimedia、QML 等，请勿勾选。")
        self.error_popup_checkbox = QCheckBox('添错误窗', self)
        self.error_popup_checkbox.setChecked(True)
        self.error_popup_checkbox.setToolTip("在脚本中注入一个全局异常捕获钩子。\n当程序崩溃时，会弹出一个包含错误信息的窗口，而不是直接闪退。便于调试。")
        self.use_lto_checkbox = QCheckBox('LTO优化', self)
        self.use_lto_checkbox.setChecked(True)
        self.use_lto_checkbox.setToolTip("链接时优化(Link Time Optimization)。一种编译器高级优化技术，\n可以提升最终程序的运行速度，但会显著增加编译时间。")
        self.scan_project_checkbox = QCheckBox('递归扫描', self)
        self.scan_project_checkbox.setChecked(False)
        self.scan_project_checkbox.setToolTip("除了分析主脚本外，还会扫描项目目录下的所有.py文件来查找依赖。\n当项目由多个模块组成时，必须勾选此项。")
        self.keep_venv_checkbox = QCheckBox('保留环境', self)
        self.keep_venv_checkbox.setChecked(False)
        self.keep_venv_checkbox.setToolTip("保留打包过程中创建的venv虚拟环境和下载的工具（如MinGW）。\n便于下次打包时复用，节省时间和流量，也方便手动调试环境。")
        
        self.probe_duration_label = QLabel('秒探测', self)
        self.probe_duration_label.setStyleSheet(f'font-size: {self.base_font_size}pt; color: #000000;')
        self.probe_duration_input = QLineEdit(self)
        self.probe_duration_input.setText('3')
        self.probe_duration_input.setMaxLength(2)
        self.probe_duration_input.setAlignment(Qt.AlignCenter)
        self.probe_duration_input.setFixedSize(self.s(12), self.s(12))
        self.probe_duration_input.setToolTip("深度探测模式的超时时间（秒），范围3-10秒。\n较大的脚本建议设置更长时间。")
        self.probe_duration_input.setStyleSheet(f'border: 1px solid #cccccc; border-radius: {self.s(1)}px; padding: 0px; font-size: 5pt;')
        
        self.options_grid.addWidget(self.use_upx_checkbox, 0, 0)
        self.options_grid.addWidget(self.hide_console_checkbox, 0, 1)
        self.options_grid.addWidget(self.python_opt_checkbox, 0, 2)
        self.options_grid.addWidget(self.use_antibloat_checkbox, 0, 3)
        self.options_grid.addWidget(self.pyqt_trim_checkbox, 0, 4)
        self.options_grid.addWidget(self.error_popup_checkbox, 1, 0)
        self.options_grid.addWidget(self.use_lto_checkbox, 1, 1)
        self.options_grid.addWidget(self.scan_project_checkbox, 1, 2)
        self.options_grid.addWidget(self.keep_venv_checkbox, 1, 3)
        for col in range(5):
            self.options_grid.setColumnStretch(col, 1)
        
        probe_duration_layout = QHBoxLayout()
        probe_duration_layout.setSpacing(self.s(3))
        probe_duration_layout.addWidget(self.probe_duration_input)
        probe_duration_layout.addWidget(self.probe_duration_label)
        probe_duration_layout.addStretch()
        self.options_grid.addLayout(probe_duration_layout, 1, 4)
        self.start_btn = QPushButton('执行', self)
        self.start_btn.setEnabled(False)
        self.start_btn.setStyleSheet(f'''
            QPushButton {{
                background-color: #2196f3; color: white; border: none;
                border-radius: {s(3)}px; padding: {s(4)}px {s(8)}px;
                font-size: 7pt; font-weight: normal; font-family: '{base_font_family}';
            }}
            QPushButton:hover {{ background-color: #1e88e5; }}
            QPushButton:pressed {{ background-color: #1976d2; }}
            QPushButton:disabled {{ background-color: #e0e0e0; color: #999; }}
        ''')
        self.start_btn.clicked.connect(self.toggle_packaging)
        self.pyqt_trim_checkbox.clicked.connect(self.on_pyqt_trim_clicked)
        self.scan_project_checkbox.stateChanged.connect(self._on_scan_project_changed)
        self.include_input.textChanged.connect(lambda _text: self._invalidate_pyqt_trim_selection('提示: 手动导入项已变更，请重新点击Qt瘦身进行自检'))
        self.is_packaging = False
        self.log_box = QTextEdit(self)
        self.log_box.setReadOnly(True)
        self.log_box.setStyleSheet(f'''
            QTextEdit {{
                font-family: 'Consolas', 'Microsoft YaHei UI', monospace;
                font-size: 7pt;
                background-color: #ffffff; color: #333333;
                border: 1px solid #cccccc; border-radius: {s(3)}px;
                padding: {s(6)}px;
            }}
        ''')
        self.clear_log_btn = QPushButton('清空', self)
        self.clear_log_btn.setStyleSheet(f'''
            QPushButton {{
                color: white; border: none;
                border-radius: {s(3)}px; padding: {s(4)}px;
                font-size: 7pt; font-family: '{base_font_family}';
                min-width: {s(22)}px;
                background-color: #0d47a1;
            }}
            QPushButton:hover {{ background-color: #002171; }}
            QPushButton:pressed {{ background-color: #000051; }}
        ''')
        self.clear_log_btn.clicked.connect(self.log_box.clear)
        self.layout.addWidget(self.group_io)
        self.layout.addWidget(self.group_files)
        self.group_modules = QGroupBox("模块过滤")
        self.group_modules.setStyleSheet(f"QGroupBox {{font-size: 7pt;border: 1px solid #2196f3;border-radius: {s(3)}px; margin-top: {s(5)}px; padding-top: {s(5)}px; }} QGroupBox::title {{ subcontrol-origin: margin; subcontrol-position: top left; left: {s(8)}px; padding: 0 2px; }}")
        self.modules_layout = QGridLayout(self.group_modules)
        self.modules_layout.setSpacing(s(5))
        self.modules_layout.addWidget(self.include_input, 0, 0)
        self.modules_layout.addWidget(self.exclude_input, 1, 0)
        self.layout.addWidget(self.group_modules)
        self.layout.addWidget(self.group_options)
        self.progress_layout = QHBoxLayout()
        self.progress_bar = QProgressBar(self)
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setFormat('%p%')
        self.progress_bar.setStyleSheet(f'''
            QProgressBar {{
                border: none;
                border-radius: {s(4)}px;
                text-align: center;
                font-size: 7pt;
                color: #555;
                background-color: #e9ecef;
                height: {s(12)}px;
            }}
            QProgressBar::chunk {{
                background-color: #4caf50;
                border-radius: {s(4)}px;
            }}
        ''')
        self.progress_status = QLabel('等待开始...', self)
        self.progress_status.setStyleSheet(f'color: #666; font-size: 7pt;')
        self.progress_layout.addWidget(self.clear_log_btn)
        self.progress_layout.addWidget(self.progress_bar)
        self.progress_layout.addWidget(self.progress_status)
        self.progress_layout.addWidget(self.start_btn)
        self.layout.addLayout(self.progress_layout)
        self.layout.addWidget(self.log_box, 1)
        self.thread = None
        self.worker = None
        self.icon_path = None
        self.selected_file_path = None
        self.additional_files = []
        self.batch_scripts = []  
        self.batch_icons = {}  
        self.current_batch_index = 0  
        self.is_batch_mode = False  
    def _set_pyqt_trim_state(self, checked):
        self.pyqt_trim_checkbox.blockSignals(True)
        self.pyqt_trim_checkbox.setChecked(checked)
        self.pyqt_trim_checkbox.blockSignals(False)
    def _invalidate_pyqt_trim_selection(self, reason=None):
        if hasattr(self, 'pyqt_trim_checkbox') and self.pyqt_trim_checkbox.isChecked():
            self._set_pyqt_trim_state(False)
            if reason:
                self.update_log(reason)
    def _on_scan_project_changed(self, _state):
        self._invalidate_pyqt_trim_selection('提示: 递归扫描设置已变更，请重新点击Qt瘦身进行自检')
    def _get_effective_icon_for_script(self, script_path):
        if self.is_batch_mode:
            batch_icon = self.batch_icons.get(script_path)
            if batch_icon and os.path.exists(batch_icon):
                return batch_icon
        elif self.icon_path and os.path.exists(self.icon_path):
            return self.icon_path
        base_no_ext = os.path.splitext(script_path)[0]
        for ext in ['.ico', '.png', '.jpg', '.jpeg', '.bmp', '.gif', '.webp']:
            candidate = base_no_ext + ext
            if os.path.exists(candidate):
                return candidate
        return None
    def _get_qt_trim_target_scripts(self, script_paths=None):
        raw_paths = script_paths
        if raw_paths is None:
            if self.is_batch_mode and self.batch_scripts:
                raw_paths = self.batch_scripts
            elif self.selected_file_path:
                raw_paths = [self.selected_file_path]
            else:
                raw_paths = []
        normalized_paths = []
        seen = set()
        for path in raw_paths:
            if not path:
                continue
            abs_path = os.path.abspath(path)
            norm_path = os.path.normcase(abs_path)
            if norm_path in seen or not os.path.exists(abs_path):
                continue
            seen.add(norm_path)
            normalized_paths.append(abs_path)
        return normalized_paths
    def _collect_qt_trim_analysis_files(self, script_paths):
        analysis_files = set(script_paths)
        if not self.scan_project_checkbox.isChecked():
            return sorted(analysis_files)
        for script_path in script_paths:
            project_dir = os.path.dirname(script_path)
            for root, dirs, files in os.walk(project_dir):
                dirs[:] = [d for d in dirs if d not in QT_TRIM_SCAN_SKIP_DIRS and not d.startswith('.')]
                for file_name in files:
                    if file_name.endswith(('.py', '.pyw')):
                        analysis_files.add(os.path.abspath(os.path.join(root, file_name)))
        return sorted(analysis_files)
    def _parse_imports_for_qt_trim(self, file_path):
        imports = set()
        content = ''
        try:
            with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                content = f.read()
        except Exception:
            return imports, content
        try:
            tree = ast.parse(content)
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        imports.add(alias.name)
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        imports.add(node.module)
                elif isinstance(node, ast.Call):
                    if isinstance(node.func, ast.Name) and node.func.id == '__import__':
                        if node.args and isinstance(node.args[0], ast.Constant):
                            imports.add(str(node.args[0].value))
                    elif isinstance(node.func, ast.Attribute):
                        if node.func.attr == 'import_module':
                            if isinstance(node.func.value, ast.Name) and node.func.value.id == 'importlib':
                                if node.args and isinstance(node.args[0], ast.Constant):
                                    imports.add(str(node.args[0].value))
        except Exception:
            import_pattern = r'^(?:from\s+([a-zA-Z_][a-zA-Z0-9_\.]*)|import\s+([a-zA-Z_][a-zA-Z0-9_\.]*))'
            for line in content.splitlines():
                line = line.split('#')[0].strip()
                match = re.match(import_pattern, line)
                if match:
                    imports.add(match.group(1) or match.group(2))
        dynamic_import_pattern = r'(?:__import__|importlib\.import_module)\s*\(\s*[\'"]([a-zA-Z_][a-zA-Z0-9_\.]*)[\'"]'
        for match in re.finditer(dynamic_import_pattern, content):
            imports.add(match.group(1))
        return imports, content
    def _collect_qt_trim_resource_issues(self, script_paths):
        issues = set()
        candidate_paths = set()
        for file_path in self.additional_files:
            if file_path:
                candidate_paths.add(os.path.abspath(file_path))
        for script_path in script_paths:
            icon_path = self._get_effective_icon_for_script(script_path)
            if icon_path:
                candidate_paths.add(os.path.abspath(icon_path))
        for path in sorted(candidate_paths):
            if not os.path.exists(path):
                continue
            if os.path.isfile(path):
                ext = os.path.splitext(path)[1].lower()
                if ext in QT_TRIM_RISKY_RESOURCE_EXTS:
                    issues.add(f"资源文件 {os.path.basename(path)} 使用了 {ext}")
                continue
            for root, _, files in os.walk(path):
                for file_name in files:
                    ext = os.path.splitext(file_name)[1].lower()
                    if ext in QT_TRIM_RISKY_RESOURCE_EXTS:
                        rel_path = os.path.relpath(os.path.join(root, file_name), path)
                        issues.add(f"资源目录 {os.path.basename(path)} 包含 {ext} 文件: {rel_path}")
                        if len(issues) >= 6:
                            return issues
        return issues
    def _get_qt_trim_manual_include_issues(self):
        issues = set()
        include_text = self.include_input.text().strip()
        if not include_text:
            return issues
        for item in include_text.split(','):
            module_name = item.strip()
            if not module_name:
                continue
            module_name = module_name.split('=')[0].strip()
            if module_name.startswith(QT_TRIM_BLOCKED_BINDINGS):
                issues.add(f"手动导入项包含 {module_name}")
            elif module_name.startswith('PyQt5.') and module_name not in QT_TRIM_ALLOWED_PYQT5_IMPORTS:
                issues.add(f"手动导入项包含 {module_name}")
        return issues
    def _analyze_pyqt_trim_eligibility(self, script_paths=None):
        target_scripts = self._get_qt_trim_target_scripts(script_paths)
        if not target_scripts:
            return False, ['请先选择Python脚本后再使用Qt瘦身']
        issues = set()
        main_pyqt5_count = 0
        for script_path in target_scripts:
            imports, _ = self._parse_imports_for_qt_trim(script_path)
            script_name = os.path.basename(script_path)
            has_pyqt5 = False
            for import_name in imports:
                if import_name.startswith('PyQt5'):
                    has_pyqt5 = True
                if import_name.startswith(QT_TRIM_BLOCKED_BINDINGS):
                    issues.add(f'{script_name}: 检测到 {import_name}，Qt瘦身仅支持 PyQt5')
                elif import_name.startswith('PyQt5.') and import_name not in QT_TRIM_ALLOWED_PYQT5_IMPORTS:
                    issues.add(f'{script_name}: 检测到 {import_name}')
            if has_pyqt5:
                main_pyqt5_count += 1
            else:
                issues.add(f'{script_name}: 未检测到 PyQt5 Widgets 导入')
        for file_path in self._collect_qt_trim_analysis_files(target_scripts):
            _, content = self._parse_imports_for_qt_trim(file_path)
            if not content:
                continue
            display_name = os.path.basename(file_path)
            lowered_content = content.lower()
            for symbol in QT_TRIM_BLOCKED_SYMBOLS:
                if symbol.lower() in lowered_content:
                    issues.add(f'{display_name}: 检测到 {symbol}')
            for ext in QT_TRIM_RISKY_RESOURCE_EXTS:
                if ext in lowered_content:
                    issues.add(f'{display_name}: 检测到 {ext} 资源引用')
        issues.update(self._collect_qt_trim_resource_issues(target_scripts))
        issues.update(self._get_qt_trim_manual_include_issues())
        if main_pyqt5_count != len(target_scripts):
            issues.add('当前选择中存在不适合启用Qt瘦身的脚本')
        return len(issues) == 0, sorted(issues)
    def _show_qt_trim_warning(self, issues):
        preview = issues[:8]
        message = '当前脚本不适合开启Qt瘦身，已自动取消勾选。\n\n'
        message += '\n'.join(f'- {item}' for item in preview)
        if len(issues) > len(preview):
            message += f'\n- 另有 {len(issues) - len(preview)} 项未展开'
        message += '\n\n如需启用，请先移除相关 Qt 模块或资源后再试。'
        QMessageBox.warning(self, 'Qt瘦身不可用', message)
    def _ensure_pyqt_trim_allowed(self, script_paths=None, notify_success=False):
        is_allowed, issues = self._analyze_pyqt_trim_eligibility(script_paths)
        if not is_allowed:
            self._set_pyqt_trim_state(False)
            self.update_log('⚠ Qt瘦身自检未通过，已自动取消勾选')
            self._show_qt_trim_warning(issues)
            return False
        if notify_success:
            self.update_log('✓ Qt瘦身自检通过，可安全启用')
        return True
    def on_pyqt_trim_clicked(self, checked):
        if checked:
            self._ensure_pyqt_trim_allowed(notify_success=True)
    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
    def dropEvent(self, event):
        urls = event.mimeData().urls()
        pos_in_group = self.group_files.mapFrom(self, event.pos())
        target_is_files_group = self.group_files.rect().contains(pos_in_group)
        dropped_scripts = []
        scripts_changed = False
        resources_changed = False
        icon_changed = False
        for url in urls:
            file_path = url.toLocalFile()
            if not os.path.exists(file_path):
                continue
            if target_is_files_group:
                if file_path not in self.additional_files:
                    self.additional_files.append(file_path)
                    prefix = '📁 ' if os.path.isdir(file_path) else '📄 '
                    self.additional_list.addItem(f'{prefix}{os.path.basename(file_path)}')
                    self.update_log(f'添加附加资源: {file_path}')
                    self.scan_project_checkbox.setChecked(True)
                    resources_changed = True
                continue
            if os.path.isdir(file_path):
                if file_path not in self.additional_files:
                    self.additional_files.append(file_path)
                    self.additional_list.addItem(f'📁 {os.path.basename(file_path)}')
                    self.update_log(f'添加附加文件夹: {file_path}')
                    self.scan_project_checkbox.setChecked(True)
                    resources_changed = True
            else:
                ext = os.path.splitext(file_path)[1].lower()
                if ext in ['.py', '.pyw']:
                    dropped_scripts.append(file_path)
                    scripts_changed = True
                elif ext in ['.ico', '.png', '.jpg', '.jpeg', '.bmp', '.gif', '.webp'] and not self.icon_path:
                    self.icon_path = file_path
                    self.icon_input.setText(file_path)
                    self.setWindowIcon(QIcon(file_path))
                    self.update_log(f'已选择图标: {file_path}')
                    icon_changed = True
                else:
                    if file_path not in self.additional_files:
                        self.additional_files.append(file_path)
                        self.additional_list.addItem(f'📄 {os.path.basename(file_path)}')
                        self.update_log(f'添加附加文件: {file_path}')
                        self.scan_project_checkbox.setChecked(True)
                        resources_changed = True
        if dropped_scripts:
            if len(dropped_scripts) == 1:
                self.selected_file_path = dropped_scripts[0]
                self.script_input.setText(dropped_scripts[0])
                self.start_btn.setEnabled(True)
                self.update_log(f'已选择脚本: {dropped_scripts[0]}')
                self.is_batch_mode = False
                self.batch_scripts = []
            else:
                self.batch_scripts = dropped_scripts
                self.is_batch_mode = True
                self.current_batch_index = 0
                self.batch_icons = {}
                for script_path in dropped_scripts:
                    base_no_ext = os.path.splitext(script_path)[0]
                    for ext in ['.ico', '.png', '.jpg', '.jpeg', '.bmp', '.gif', '.webp']:
                        icon_candidate = base_no_ext + ext
                        if os.path.exists(icon_candidate):
                            self.batch_icons[script_path] = icon_candidate
                            break
                self.script_input.setText(f'批量模式：已选择 {len(dropped_scripts)} 个脚本')
                self.start_btn.setEnabled(True)
                self.update_log(f'批量打包模式：已选择 {len(dropped_scripts)} 个脚本')
                for i, path in enumerate(dropped_scripts, 1):
                    icon_info = f" (图标: {os.path.basename(self.batch_icons[path])})" if path in self.batch_icons else ""
                    self.update_log(f'  {i}. {os.path.basename(path)}{icon_info}')
        if scripts_changed:
            self._invalidate_pyqt_trim_selection('提示: 脚本已变更，请重新点击Qt瘦身进行自检')
        elif icon_changed:
            self._invalidate_pyqt_trim_selection('提示: 图标资源已变更，请重新点击Qt瘦身进行自检')
        elif resources_changed:
            self._invalidate_pyqt_trim_selection('提示: 附加资源已变更，请重新点击Qt瘦身进行自检')
    def check_upx_availability(self):
        if getattr(sys, 'frozen', False):
            app_dir = os.path.dirname(sys.executable)
        else:
            app_dir = os.path.dirname(os.path.abspath(__file__))
        upx_name = 'upx.exe'
        plugins_dir = os.path.join(app_dir, 'plugins')
        upx_local_path = os.path.join(plugins_dir, upx_name)
        upx_found = False
        if os.path.exists(upx_local_path):
            current_path = os.environ.get('PATH', '')
            if plugins_dir not in current_path.split(os.pathsep):
                os.environ['PATH'] = plugins_dir + os.pathsep + current_path
            upx_found = True
        else:
            upx_found = bool(shutil.which(upx_name))
        if not upx_found:
            reply = QMessageBox.question(
                self, 'UPX未找到',
                '未找到UPX压缩工具，是否继续打包（不使用UPX压缩）？\n\n'
                '提示：可将upx.exe放到程序同目录下，或添加到系统PATH',
                QMessageBox.Yes | QMessageBox.No, QMessageBox.No
            )
            return (reply == QMessageBox.Yes), False
        return True, True
    def select_script(self):
        """选择脚本 - 支持单选和多选"""
        file_paths, _ = QFileDialog.getOpenFileNames(
            self, '选择Python脚本（可多选）', '',
            'Python文件 (*.py *.pyw);;所有文件 (*.*)'
        )
        if file_paths:
            if len(file_paths) == 1:
                self.selected_file_path = file_paths[0]
                self.script_input.setText(file_paths[0])
                self.start_btn.setEnabled(True)
                self.update_log(f'已选择脚本: {file_paths[0]}')
                self.is_batch_mode = False
                self.batch_scripts = []
            else:
                self.batch_scripts = file_paths
                self.is_batch_mode = True
                self.current_batch_index = 0
                self.batch_icons = {}
                for script_path in file_paths:
                    base_no_ext = os.path.splitext(script_path)[0]
                    for ext in ['.ico', '.png', '.jpg', '.jpeg', '.bmp', '.gif', '.webp']:
                        icon_candidate = base_no_ext + ext
                        if os.path.exists(icon_candidate):
                            self.batch_icons[script_path] = icon_candidate
                            break
                self.script_input.setText(f'批量模式：已选择 {len(file_paths)} 个脚本')
                self.start_btn.setEnabled(True)
                self.update_log(f'批量打包模式：已选择 {len(file_paths)} 个脚本')
                for i, path in enumerate(file_paths, 1):
                    icon_info = f" (图标: {os.path.basename(self.batch_icons[path])})" if path in self.batch_icons else ""
                    self.update_log(f'  {i}. {os.path.basename(path)}{icon_info}')
            self._invalidate_pyqt_trim_selection('提示: 脚本已变更，请重新点击Qt瘦身进行自检')
    def add_additional_file(self):
        file_paths, _ = QFileDialog.getOpenFileNames(
            self, '选择附加文件', '',
            '所有文件 (*.*)'
        )
        for file_path in file_paths:
            if file_path and file_path not in self.additional_files:
                self.additional_files.append(file_path)
                self.additional_list.addItem(f'📄 {os.path.basename(file_path)}')
                self.update_log(f'添加附加文件: {file_path}')
                self.scan_project_checkbox.setChecked(True)
                self._invalidate_pyqt_trim_selection('提示: 附加资源已变更，请重新点击Qt瘦身进行自检')
    def add_additional_folder(self):
        folder_path = QFileDialog.getExistingDirectory(self, '选择附加文件夹', '')
        if folder_path and folder_path not in self.additional_files:
            self.additional_files.append(folder_path)
            self.additional_list.addItem(f'📁 {os.path.basename(folder_path)}')
            self.update_log(f'添加附加文件夹: {folder_path}')
            self.scan_project_checkbox.setChecked(True)
            self._invalidate_pyqt_trim_selection('提示: 附加资源已变更，请重新点击Qt瘦身进行自检')
    def remove_additional_item(self):
        current_row = self.additional_list.currentRow()
        if current_row >= 0:
            removed_path = self.additional_files.pop(current_row)
            self.additional_list.takeItem(current_row)
            self.update_log(f'移除附加项: {removed_path}')
            self._invalidate_pyqt_trim_selection('提示: 附加资源已变更，请重新点击Qt瘦身进行自检')
    def select_icon(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, '选择图标文件', '',
            '图片文件 (*.ico *.png *.jpg *.jpeg *.bmp *.gif *.webp);;所有文件 (*.*)'
        )
        if file_path:
            self.icon_path = file_path
            self.icon_input.setText(file_path)
            self.setWindowIcon(QIcon(file_path))
            self.update_log(f'已选择图标: {file_path}')
            self._invalidate_pyqt_trim_selection('提示: 图标资源已变更，请重新点击Qt瘦身进行自检')
    def cancel_packaging(self):
        if self.worker:
            self.worker.cancel()
            self.update_log('⚠ 正在取消打包...')
    def toggle_packaging(self):
        if self.is_packaging:
            self.cancel_packaging()
            return
        if self.is_batch_mode and self.batch_scripts:
            if self.current_batch_index >= len(self.batch_scripts):
                QMessageBox.information(self, '批量打包完成', f'所有 {len(self.batch_scripts)} 个脚本已打包完成！')
                self.is_batch_mode = False
                self.batch_scripts = []
                self.current_batch_index = 0
                return
            current_script = self.batch_scripts[self.current_batch_index]
            current_icon = self.batch_icons.get(current_script, None)
            if not os.path.exists(current_script):
                QMessageBox.warning(self, '文件不存在', f'脚本文件已不存在:\n{current_script}')
                self.current_batch_index += 1
                self.toggle_packaging()  
                return
            self.update_log(f'\n【批量打包 {self.current_batch_index + 1}/{len(self.batch_scripts)}】')
            self.update_log(f'当前脚本: {os.path.basename(current_script)}')
            actual_use_upx = self.use_upx_checkbox.isChecked()
            if actual_use_upx:
                should_continue, actual_use_upx = self.check_upx_availability()
                if not should_continue:
                    return
                if not actual_use_upx:
                    self.use_upx_checkbox.setChecked(False)
            self.start_packaging(current_script, actual_use_upx, icon_path=current_icon)
            return
        if not self.selected_file_path:
            QMessageBox.warning(self, '未选择文件', '请先选择一个Python脚本文件')
            return
        if not os.path.exists(self.selected_file_path):
            QMessageBox.warning(self, '文件不存在', f'选择的脚本文件已不存在:\n{self.selected_file_path}')
            self.selected_file_path = None
            self.script_input.clear()
            self.start_btn.setEnabled(False)
            return
        actual_use_upx = self.use_upx_checkbox.isChecked()
        if actual_use_upx:
            should_continue, actual_use_upx = self.check_upx_availability()
            if not should_continue:
                return
            if not actual_use_upx:
                self.use_upx_checkbox.setChecked(False)
        self.start_packaging(self.selected_file_path, actual_use_upx)
    def start_packaging(self, file_path, use_upx, icon_path=None):
        if self.pyqt_trim_checkbox.isChecked() and not self._ensure_pyqt_trim_allowed([file_path]):
            return
        self.is_packaging = True
        self.start_btn.setText('取消')
        self.start_btn.setStyleSheet(f'''
            QPushButton {{
                background-color: #f44336; color: white; border: none;
                border-radius: {self.s(3)}px; padding: {self.s(4)}px {self.s(8)}px;
                font-size: 7pt; font-weight: normal; font-family: 'Microsoft YaHei UI';
            }}
            QPushButton:hover {{ background-color: #e53935; }}
            QPushButton:pressed {{ background-color: #d32f2f; }}
        ''')
        self.script_btn.setEnabled(False)
        self.icon_btn.setEnabled(False)
        self.log_box.clear()
        self.thread = QThread()
        exclude_text = self.exclude_input.text().strip()
        exclude_modules = [m.strip() for m in exclude_text.split(',') if m.strip()] if exclude_text else []
        include_text = self.include_input.text().strip()
        include_modules = [m.strip() for m in include_text.split(',') if m.strip()] if include_text else []
        add_error_popup = self.error_popup_checkbox.isChecked()
        
        # 获取并验证探测时长
        try:
            probe_duration = int(self.probe_duration_input.text())
            probe_duration = max(3, min(10, probe_duration))  # 限制在3-10秒之间
        except ValueError:
            probe_duration = 3
            self.probe_duration_input.setText('3')
            self.update_log('⚠ 探测时长设置无效，使用默认值3秒')
        
        final_icon_path = icon_path if icon_path else self.icon_path
        if not final_icon_path:
            base_no_ext = os.path.splitext(file_path)[0]
            for ext in ['.ico', '.png', '.jpg', '.jpeg', '.bmp', '.gif', '.webp']:
                candidate = base_no_ext + ext
                if os.path.exists(candidate):
                    final_icon_path = candidate
                    self.update_log(f"提示: 自动检测到同名图标: {os.path.basename(candidate)}")
                    break
        self.worker = PackagerWorker(
            file_path,
            icon_path=final_icon_path,
            keep_venv=self.keep_venv_checkbox.isChecked(),
            additional_files=self.additional_files,
            use_upx=use_upx,
            hide_console=self.hide_console_checkbox.isChecked(),
            exclude_modules=exclude_modules,
            include_modules=include_modules,
            add_error_popup=add_error_popup,
            use_lto=self.use_lto_checkbox.isChecked(),
            python_optimize=self.python_opt_checkbox.isChecked(),
            scan_project=self.scan_project_checkbox.isChecked(),
            use_antibloat=self.use_antibloat_checkbox.isChecked(),
            use_pyqt_widgets_trim=self.pyqt_trim_checkbox.isChecked(),
            probe_duration=probe_duration
        )
        self.worker.moveToThread(self.thread)
        self.thread.started.connect(self.worker.run)
        self.worker.finished.connect(self.on_packaging_finished)
        self.worker.finished.connect(self.thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)
        self.thread.finished.connect(lambda: setattr(self, 'thread', None))
        self.thread.finished.connect(lambda: setattr(self, 'worker', None))
        self.worker.log_message.connect(self.update_log)
        self.worker.progress_update.connect(self.update_progress)
        self.progress_bar.setValue(0)
        self.progress_status.setText('正在启动...')
        self.thread.start()
    def update_log(self, message):
        if message.startswith('✓'):
            self.log_box.append(f'<span style="color: #2e7d32;">{message}</span>')
        elif message.startswith('✗') or message.startswith('错误'):
            self.log_box.append(f'<span style="color: #c62828;">{message}</span>')
        elif message.startswith('⚠') or message.startswith('警告'):
            self.log_box.append(f'<span style="color: #ef6c00;">{message}</span>')
        elif message.startswith('【') or message.startswith('='):
            self.log_box.append(f'<span style="color: #1565c0; font-weight: bold;">{message}</span>')
        elif message.startswith('▶'):
            self.log_box.append(f'<span style="color: #7b1fa2;">{message}</span>')
        elif 'ERROR' in message:
            self.log_box.append(f'<span style="color: #c62828; font-weight: bold;">{message}</span>')
        elif 'WARNING' in message or 'Failed' in message:
            self.log_box.append(f'<span style="color: #ef6c00;">{message}</span>')
        else:
            self.log_box.append(f'<span style="color: #333;">{message}</span>')
        scrollbar = self.log_box.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
    def update_progress(self, value, status):
        self.progress_bar.setValue(value)
        self.progress_status.setText(status)
    def on_packaging_finished(self, success, result_path):
        self.is_packaging = False
        self.start_btn.setText('执行')
        self.start_btn.setStyleSheet(f'''
            QPushButton {{
                background-color: #2196f3; color: white; border: none;
                border-radius: {self.s(3)}px; padding: {self.s(4)}px {self.s(8)}px;
                font-size: 7pt; font-weight: normal; font-family: 'Microsoft YaHei UI';
            }}
            QPushButton:hover {{ background-color: #1e88e5; }}
            QPushButton:pressed {{ background-color: #1976d2; }}
            QPushButton:disabled {{ background-color: #e0e0e0; color: #999; }}
        ''')
        self.script_btn.setEnabled(True)
        self.icon_btn.setEnabled(True)
        if success:
            self.progress_status.setText('打包成功!')
            QApplication.beep()
            if os.path.exists(result_path):
                try:
                    file_size_bytes = os.path.getsize(result_path)
                    file_size_mb = file_size_bytes / (1024 * 1024)
                    self.update_log(f"  应用大小: {file_size_mb:.2f} MB")
                except Exception as e:
                    self.update_log(f"⚠ 无法获取文件大小: {e}")
            if self.is_batch_mode and self.batch_scripts:
                self.current_batch_index += 1
                if self.current_batch_index < len(self.batch_scripts):
                    self.update_log(f'\n✓ 第 {self.current_batch_index}/{len(self.batch_scripts)} 个脚本打包完成')
                    self.update_log(f'准备打包下一个脚本...\n')
                    from PyQt5.QtCore import QTimer
                    QTimer.singleShot(1000, self.continue_batch_packaging)
                else:
                    self.update_log(f'\n{"=" * 50}')
                    self.update_log(f'🎉 批量打包全部完成！')
                    self.update_log(f'   共成功打包 {len(self.batch_scripts)} 个脚本')
                    self.update_log(f'{"=" * 50}')
                    QApplication.beep()
                    self.is_batch_mode = False
                    self.batch_scripts = []
                    self.current_batch_index = 0
        else:
            self.progress_status.setText('打包失败')
            self.progress_bar.setValue(0)
            if self.is_batch_mode and self.batch_scripts:
                reply = QMessageBox.question(
                    self, '打包失败',
                    f'第 {self.current_batch_index + 1}/{len(self.batch_scripts)} 个脚本打包失败\n\n'
                    f'原因: {result_path}\n\n'
                    f'是否继续打包剩余脚本？',
                    QMessageBox.Yes | QMessageBox.No, QMessageBox.Yes
                )
                if reply == QMessageBox.Yes:
                    self.current_batch_index += 1
                    if self.current_batch_index < len(self.batch_scripts):
                        from PyQt5.QtCore import QTimer
                        QTimer.singleShot(1000, self.continue_batch_packaging)
                    else:
                        self.is_batch_mode = False
                        self.batch_scripts = []
                else:
                    self.is_batch_mode = False
                    self.batch_scripts = []
                    self.current_batch_index = 0
            else:
                QMessageBox.critical(self, '打包失败', f'Nuitka编译失败\n\n原因: {result_path}\n\n请查看日志了解详情')
    def continue_batch_packaging(self):
        """继续批量打包下一个脚本"""
        if self.is_batch_mode and self.batch_scripts and self.current_batch_index < len(self.batch_scripts):
            self.toggle_packaging()
    def closeEvent(self, event):
        self.settings.setValue('geometry', self.saveGeometry())
        if self.thread and self.thread.isRunning():
            reply = QMessageBox.question(
                self, '确认退出',
                '打包进程正在运行，确定要退出吗？',
                QMessageBox.Yes | QMessageBox.No, QMessageBox.No
            )
            if reply == QMessageBox.Yes:
                if self.worker:
                    self.worker.cancel()
                if self.thread:
                    self.thread.quit()
                    if not self.thread.wait(5000):
                        self.thread.terminate()
                        self.thread.wait(2000)
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()
if __name__ == '__main__':
    import multiprocessing
    multiprocessing.freeze_support()
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps)
    os.environ["QT_AUTO_SCREEN_SCALE_FACTOR"] = "1"
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    ex = App()
    ex.show()
    sys.exit(app.exec_())
