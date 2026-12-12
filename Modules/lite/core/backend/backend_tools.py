from .. import shared
from ...utils import LINK_REGEX, BuildSuffixTree, account_dict, add_login_account, get_ext_groups
from ...bootstrap import time, psutil, logging, unquote, subprocess, pyperclip, Path


class Backend_Tools:
    # 取得配置的用戶名和密碼
    def get_config(self, original=False) -> tuple:
        username, password = next(
            iter(
                account_dict.get(
                    # 請求用戶名, 並進行清理, 作為 key
                    self.clean_text(shared.msg.request("username")),
                    account_dict.get(shared.account),
                ).items()
            )
        )

        if original:
            for app in [self.clean_text(shared.msg.request("serverid")), self.app_list[0]]:
                if app in shared.appid_dict:
                    return username, app
        else:
            appid = shared.appid_dict.get(
                self.clean_text(shared.msg.request("serverid")),
                next(iter(shared.appid_dict.values())),
            )
            return appid, username, password

    # 分析輸入到 console 的內容
    def console_analysis(self, text) -> str | list:
        for Key, message in self.error_rule.items():
            if Key in text:
                return message

    # 取得不重複的路徑
    def get_unique_path(self, path) -> Path:
        index = 1
        [parent, stem, suffix] = path.parent, path.stem, path.suffix
        while path.exists():
            path = parent / f"{stem} ({index}){suffix}"
            index += 1
        return path

    # 監聽剪貼簿, 自動輸入
    def listen_clipboard(self):
        pyperclip.copy("")  # 避免開啟直接貼上

        def loop():
            clipboard = pyperclip.paste().strip()

            if LINK_REGEX.match(clipboard) and clipboard not in self.capture_record:
                self.capture_record.add(clipboard)
                shared.msg.emit(
                    "input_operat", "insert", f"{unquote(clipboard)}\n"
                )  # unquote 是沒必要的, 方便觀看而已

            self.after(300, loop)

        loop()

    # 監聽下載時網路流量
    def listen_network(self, process):
        net_io = psutil.net_io_counters()
        bytes_initial = net_io.bytes_sent + net_io.bytes_recv  # 計算初始的總流量

        while process.poll() is None:
            net_io = psutil.net_io_counters()
            bytes_current = net_io.bytes_sent + net_io.bytes_recv  # 當前總流量

            # 計算流量速度
            shared.msg.emit(
                "title_change",
                (
                    f"{total_speed:.2f} KB/s"
                    if (total_speed := (bytes_current - bytes_initial) / 1e3) < 1e3
                    else f"{(total_speed / 1e3):.2f} MB/s"
                ),
            )

            bytes_initial = bytes_current
            time.sleep(1)

    # 先調用編譯搜尋樹
    def build_searcher(self):
        self.searcher = BuildSuffixTree(self.app_list)

    # 後續調用搜尋結果
    def search_list(self, text) -> list:
        return list(self.searcher.search(text)) if text else self.app_list

    # 用於 file_merge 的移動操作
    def move_files(self, data_table, selected):
        merge_path = shared.save_path / shared.integrate_folder
        merge_path.mkdir(parents=True, exist_ok=True)
        move_file = [data_table[select] for select in selected]

        for files in move_file:
            for file in files:
                relative_path = file.relative_to(
                    shared.save_path
                )  # 獲取 file 在 shared.save_path 下的相對路徑
                parts = relative_path.parts

                try:
                    if len(parts) > 1:  # 有父資料夾
                        top_folder = parts[0]  # 取得最上層資料夾名稱
                        parent_folder = file.parent.name  # 取得檔案父資料夾名稱

                        if top_folder == parent_folder:
                            new_name = f"[{top_folder}] {file.name}"
                        else:
                            new_name = f"[{top_folder}] {parent_folder} - {file.name}"
                    else:
                        new_name = file.name

                    file.rename(merge_path / new_name)
                except Exception as e:
                    logging.warning(e)

        shared.msg.emit("merge_success_show", merge_path)

    def _extract_path_normalize(self, value) -> list:
        return value if isinstance(value, list) else ([value] if value else [])

    # 提取 pkg
    def extract_pkg(self, path, notify=False, ext_groups=None):
        ext_groups = get_ext_groups(path) if ext_groups is None else ext_groups

        paths = [p for k in ("pkg", "tex") for p in self._extract_path_normalize(ext_groups.get(k))]

        if paths:

            # 如果中途被刪除, 關閉該功能
            if not shared.repkg_exe.exists():
                shared.enable_extract_pkg = False
                if notify:
                    shared.msg.emit(
                        "extract_info_show",
                        "error",
                        shared.transl("提取失敗"),
                        f"{shared.transl('找不到')} {shared.repkg_exe}",
                    )
                return

            for pkg in paths:
                # 沒有處理 被占用中的檔案, 無法提取問題 (不影響功能)
                command = [shared.repkg_exe, "extract", pkg, "-o", path, "-r", "-t", "-s"]

                process = subprocess.Popen(
                    command,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    creationflags=subprocess.CREATE_NO_WINDOW,
                )

                output, _ = process.communicate()
                if process.returncode == 0:
                    if notify:
                        shared.msg.emit(
                            "extract_info_show",
                            "info",
                            shared.transl("提取完成"),
                            f"{shared.transl('成功提取')} {len(paths)} {shared.transl('個 PKG 檔案')}",
                        )
                    # ! 如果有需要, 要檢測 repkg 的提取資訊, 確保沒有出錯, 才刪除原始 pkg 文件, 不然會誤刪
                    pkg.unlink()

            ext_groups = get_ext_groups(path)
            if ext_groups.get("tex"):
                self.extract_pkg(path, False, ext_groups)  # 遞迴提取 pkg 中的 tex

        elif notify:
            shared.msg.emit(
                "extract_info_show",
                "error",
                shared.transl("提取失敗"),
                shared.transl("找不到 PKG 檔案"),
            )

    # 自訂登入處理
    def login_processing(self, text):
        shared.msg.emit("console_insert", "Login Success!\n", "login")

        token = text.split()
        for i, t in enumerate(token):
            if t == "-username" and i + 1 < len(token):
                account = token[i + 1]
                add_login_account(account)
                shared.msg.emit("username_menu_refresh", account)
                break
