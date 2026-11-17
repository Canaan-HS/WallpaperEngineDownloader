import os
import sys
import winreg
import shutil
import atexit
import platform
import traceback
import threading
import webbrowser
import subprocess
import tkinter as tk

import re
import json
import time
import queue
import base64
import locale
import ctypes
import inspect
import logging
import functools

from pathlib import Path
from operator import itemgetter
from urllib.parse import unquote
from types import SimpleNamespace
from watchdog.observers import Observer
from collections import deque, defaultdict
from watchdog.events import FileSystemEventHandler
from tkinter import ttk, scrolledtext, filedialog, messagebox

import vdf
import psutil
import pyperclip
