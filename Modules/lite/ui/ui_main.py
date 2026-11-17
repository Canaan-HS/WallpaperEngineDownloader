from ..bootstrap import (
    tk,
    ttk,
    Path,
    queue,
    logging,
    filedialog,
    scrolledtext,
    messagebox,
    webbrowser,
    threading,
    pyperclip,
    Observer,
    FileSystemEventHandler,
)

from ..core import shared
from ..language import translator
from ..utils import account_list, get_ext_groups


class UI_Main:
    def __init__(self):  # 方便還原
        self.win_title = f"Wallpaper Engine {shared.transl('創意工坊下載器')}"

        x = shared.cfg_data.get(shared.simple_cfg_key.X, 200)
        y = shared.cfg_data.get(shared.simple_cfg_key.Y, 200)
        width = shared.cfg_data.get(shared.simple_cfg_key.W, 600)
        height = shared.cfg_data.get(shared.simple_cfg_key.H, 700)

        self.title(self.win_title)
        self.minsize(350, 500)
        self.geometry(f"{width}x{height}+{x}+{y}")

        try:
            self.iconbitmap(shared.icon_ico)
        except Exception as e:
            logging.info(e)

        # 開啟時 窗口置頂 (非鎖定)
        self.attributes("-topmost", True)
        self.update()
        self.attributes("-topmost", False)

        self.primary_color = "#383d48"
        self.consolo_color = "#272727"
        self.secondary_color = "#4dabf7"
        self.text_color = "#ffffff"
        self.configure(bg=self.primary_color)

        self.rowconfigure(0, weight=0)
        self.rowconfigure(1, weight=0)
        self.rowconfigure(2, weight=0)
        self.rowconfigure(3, weight=0)
        self.rowconfigure(4, weight=0)
        self.rowconfigure(5, weight=1)
        self.rowconfigure(6, weight=0)
        self.columnconfigure(0, weight=1)

        # 選擇配置
        self.title_frame = tk.Frame(self, bg=self.primary_color)
        self.title_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=5)
        self.title_frame.columnconfigure(0, weight=1)

        # 下拉選單
        self.menus_frame = tk.Frame(self, bg=self.primary_color)
        self.menus_frame.grid(row=1, column=0, sticky="ew", padx=10, pady=5)
        self.menus_frame.columnconfigure(0, weight=0)
        self.menus_frame.columnconfigure(1, weight=0)
        self.menus_frame.columnconfigure(2, weight=1)

        # 第一排按鈕框架
        self.actions_frame_1 = tk.Frame(self, bg=self.primary_color)
        self.actions_frame_1.grid(row=2, column=0, pady=2, sticky="w", padx=5)

        # 第二排按鈕框架
        self.actions_frame_2 = tk.Frame(self, bg=self.primary_color)
        self.actions_frame_2.grid(row=3, column=0, pady=2, sticky="w", padx=5)

        # 路徑文本框架
        self.path_text_frame = tk.Frame(self, bg=self.primary_color)
        self.path_text_frame.grid(row=4, column=0, sticky="ew", padx=10, pady=5)
        self.path_text_frame.columnconfigure(0, weight=1)

        # 控制台框架
        self.console_frame = tk.Frame(self, bg=self.primary_color)
        self.console_frame.grid(row=5, column=0, sticky="nsew", padx=10, pady=5)
        self.console_frame.rowconfigure(1, weight=1)
        self.console_frame.columnconfigure(0, weight=1)

        # 操作框架
        self.operate_frame = tk.Frame(self, bg=self.primary_color)
        self.operate_frame.grid(row=6, column=0, sticky="ew", padx=10, pady=5)
        self.operate_frame.rowconfigure(1, weight=1)
        self.operate_frame.columnconfigure(0, weight=1)

        self.register_object = []

        self.settings_element()
        self.display_element()
        self.input_element()

    """ ====== 特殊函數 ====== """

    def text_register(self, element, text):
        element.configure(text=shared.transl(text))
        self.register_object.append(
            (element, lambda key=text: shared.transl(key))
        )  # key=text 據說可以更安全避免 延遲綁定 問題

    """ ====== 主要元件 ====== """

    def settings_element(self):
        self.title_label = tk.Label(
            self.title_frame,
            font=("Microsoft JhengHei", 16, "bold"),
            bg=self.primary_color,
            fg=self.text_color,
        )
        self.text_register(self.title_label, "選擇配置")
        self.title_label.grid(row=0, column=0)

        self.language_var = tk.StringVar(self)
        self.language_var.set(shared.transl(shared.set_lang))

        self.init_language_rules()
        self.language_menu = ttk.Combobox(
            self.menus_frame,
            textvariable=self.language_var,
            font=("Microsoft JhengHei", 10),
            width=12,
            cursor="hand2",
            justify="center",
            state="readonly",
            values=list(self.language_rules.keys()),
        )
        self.language_menu.grid(row=0, column=0, sticky="w", padx=(0, 10))
        self.language_menu.bind("<<ComboboxSelected>>", self.language_select)

        self.username_var = tk.StringVar(self)
        self.username_var.set(
            f"{shared.transl('帳號')}->{shared.cfg_data.get(shared.simple_cfg_key.Acc, shared.account)}"
        )
        self.username_menu = ttk.Combobox(
            self.menus_frame,
            textvariable=self.username_var,
            font=("Microsoft JhengHei", 10),
            width=15,
            cursor="hand2",
            justify="center",
            state="readonly",
            values=account_list,
        )
        self.username_menu.grid(row=0, column=1, sticky="w", padx=(0, 10))

        self.serverid_var = tk.StringVar(self)
        self.serverid_var.set(
            f"{shared.transl('應用')}->{shared.cfg_data.get(shared.simple_cfg_key.App, self.app_list[0])}"
        )
        self.serverid_menu = ttk.Combobox(
            self.menus_frame,
            textvariable=self.serverid_var,
            font=("Microsoft JhengHei", 10),
            cursor="hand2",
            justify="center",
            values=self.app_list,
        )
        self.serverid_menu.grid(row=0, column=2, sticky="we")
        self.search_operat()

        self.open_website_label = tk.Label(
            self.menus_frame,
            text="🌐",
            cursor="hand2",
            bg=self.primary_color,
            fg=self.secondary_color,
            font=("Microsoft JhengHei", 17, "bold"),
        )
        self.open_website_label.grid(row=0, column=3, sticky="w", padx=(4, 0))
        self.open_website_label.bind("<Button-1>", self.open_website)

        # --- 第一排按鈕 ---
        self.manual_extract_button = tk.Button(
            self.actions_frame_1,
            font=("Microsoft JhengHei", 10, "bold"),
            cursor="hand2",
            relief="raised",
            bg=self.secondary_color,
            fg=self.text_color,
            command=self.manual_extract_pkg,
        )
        self.text_register(self.manual_extract_button, "手動提取 PKG")
        self.manual_extract_button.pack(side="left", padx=5, pady=5)

        self.extract_pkg_var = tk.BooleanVar(value=False)
        self.extract_pkg_var.set(shared.enable_extract_pkg)
        self.extract_pkg_button = tk.Checkbutton(
            self.actions_frame_1,
            variable=self.extract_pkg_var,
            font=("Microsoft JhengHei", 11, "bold"),
            bg=self.primary_color,
            fg=self.text_color,
            selectcolor=self.primary_color,
            activebackground=self.primary_color,
            activeforeground=self.text_color,
            cursor="hand2",
            command=self.set_pkg_extract,
        )
        self.text_register(self.extract_pkg_button, "自動提取 PKG")
        self.extract_pkg_button.pack(side="left", padx=5, pady=5)

        # --- 第二排按鈕 ---
        self.merge_button = tk.Button(
            self.actions_frame_2,
            font=("Microsoft JhengHei", 10, "bold"),
            cursor="hand2",
            relief="raised",
            bg=self.secondary_color,
            fg=self.text_color,
            command=self.file_merge,
        )
        self.text_register(self.merge_button, "檔案整合")
        self.merge_button.pack(side="left", padx=5, pady=5)

        self.path_button = tk.Button(
            self.actions_frame_2,
            font=("Microsoft JhengHei", 10, "bold"),
            cursor="hand2",
            relief="raised",
            bg=self.secondary_color,
            fg=self.text_color,
            command=self.set_save_path,
        )
        self.text_register(self.path_button, "修改路徑")
        self.path_button.pack(side="left", padx=5, pady=5)

        path_display_frame = tk.Frame(
            self.path_text_frame,
            bg=self.primary_color,
            borderwidth=2,
            cursor="hand2",
            relief="raised",
        )
        path_display_frame.grid(row=0, column=0, sticky="ew", pady=(0, 10))

        self.save_path_label = tk.Label(
            path_display_frame,
            text=shared.save_path,
            font=("Microsoft JhengHei", 14, "bold"),
            anchor="e",
            cursor="hand2",
            bg=self.primary_color,
            fg=self.text_color,
        )
        self.save_path_label.pack(padx=10, pady=5)

        path_display_frame.bind("<Button-1>", self.copy_save_path)
        self.save_path_label.bind("<Button-1>", self.copy_save_path)

    def display_element(self):
        self.console_label = tk.Label(
            self.console_frame,
            font=("Microsoft JhengHei", 10, "bold"),
            bg=self.primary_color,
            fg=self.text_color,
            anchor="center",
        )
        self.text_register(self.console_label, "控制台輸出")
        self.console_label.grid(row=0, column=0, sticky="nsew")

        self.console = scrolledtext.ScrolledText(
            self.console_frame,
            font=("Consolas", 12),
            borderwidth=4,
            cursor="arrow",
            relief="sunken",
            state="disabled",
            bg=self.consolo_color,
            fg=self.text_color,
        )
        self.console.tag_configure("QRCode", foreground="#0470A0", font=("Consolas", 5, "bold"))
        self.console.tag_configure("login", foreground="#DDFA36", font=("Consolas", 12, "bold"))
        self.console.tag_configure("important", foreground="#00DB00", font=("Consolas", 12, "bold"))
        self.console.grid(row=1, column=0, sticky="nsew")

    def input_element(self):
        self.input_label = tk.Label(
            self.operate_frame,
            font=("Microsoft JhengHei", 10, "bold"),
            bg=self.primary_color,
            fg=self.text_color,
            anchor="center",
        )
        self.text_register(self.input_label, "輸入創意工坊專案（每行一個，支援連結和檔案ID）")
        self.input_label.grid(row=0, column=0, sticky="nsew")

        self.input_text = scrolledtext.ScrolledText(
            self.operate_frame,
            font=("Microsoft JhengHei", 10, "bold"),
            height=5,
            borderwidth=2,
            relief="sunken",
            wrap="none",
        )
        self.input_text.grid(row=1, column=0, sticky="nsew")
        self.after(
            100, self.listen_clipboard
        )  # 避免初始化的微小延遲, 進行延遲排程 (可直接調用, 但會有微小延遲)

        for task in shared.cfg_data.get(shared.simple_cfg_key.Task, []):  # 添加舊任務數據
            self.capture_record.add(task)  # 避免複製移動位置時擷取
            self.input_operat("insert", f"{task}\n")

        self.run_button = tk.Button(
            self.operate_frame,
            font=("Microsoft JhengHei", 14, "bold"),
            borderwidth=2,
            cursor="hand2",
            relief="raised",
            bg=self.secondary_color,
            fg=self.text_color,
            command=lambda: threading.Thread(target=self.download_trigger, daemon=True).start(),
        )
        self.text_register(self.run_button, "下載")
        self.run_button.grid(row=2, column=0, sticky="ew", pady=(12, 5))

    """ ====== 互動功能 ====== """

    def open_website(self, _):
        appid = shared.appid_dict.get(self.clean_text(self.serverid_var.get()))
        webbrowser.open(f"https://steamcommunity.com/workshop/browse/?appid={appid}")

    def select_folder(self):
        return filedialog.askdirectory(
            title=shared.transl("選擇資料夾"), initialdir=shared.save_path
        )

    def set_pkg_extract(self):
        shared.enable_extract_pkg = self.extract_pkg_var.get()

    def manual_extract_pkg(self):
        path = self.select_folder()

        if path:

            def extract_info_show(icon, title, message):
                messagebox.showinfo(
                    icon=icon,
                    title=title,
                    message=message,
                    parent=self,
                )

            shared.msg.connect(extract_info_show, once=True)
            threading.Thread(target=self.extract_pkg, args=(Path(path), True), daemon=True).start()

    def set_save_path(self):
        path = self.select_folder()

        if path:
            shared.save_path = (
                Path(path) if path.endswith("myprojects") else Path(path) / shared.output_folder
            )
            self.save_path_label.config(text=shared.save_path)
            shared.save_config({"Sava_Path": str(shared.save_path)})

    def copy_save_path(self, event):
        pyperclip.copy(shared.save_path)

        popup = tk.Toplevel(self)
        popup.overrideredirect(True)
        popup.attributes("-topmost", True)

        label = tk.Label(
            popup,
            text=shared.transl("已複製"),
            font=("Microsoft JhengHei", 10),
            bg="#333333",
            fg="#FFFFFF",
            padx=5,
            pady=5,
        )
        label.pack()

        popup.update_idletasks()  # 更新窗口以計算 label 的大小
        popup.geometry(
            f"{label.winfo_reqwidth()}x{label.winfo_reqheight()}+{event.x_root - 25}+{event.y_root - 35}"
        )

        popup.grab_set()
        popup.after(800, popup.destroy)

    def init_language_rules(self):
        self.language_rules = {
            shared.transl("en_US"): "en_US",
            shared.transl("zh_TW"): "zh_TW",
            shared.transl("zh_CN"): "zh_CN",
        }

    def language_select(self, _):
        selected = self.language_rules[self.language_var.get()]

        if selected != shared.set_lang:
            old_acc_str = f"{shared.transl('帳號')}->"
            old_app_str = f"{shared.transl('應用')}->"

            shared.transl, shared.set_lang = translator(selected)  # 更新翻譯

            # 主 UI 更新
            for element, func in self.register_object:
                element.config(text=func())

            self.win_title = f"Wallpaper Engine {shared.transl('創意工坊下載器')}"
            self.title(self.win_title)

            self.init_language_rules()
            self.language_var.set(shared.transl(shared.set_lang))
            self.language_menu.config(values=list(self.language_rules.keys()))

            old_acc_var = self.username_var.get()
            if "->" in old_acc_var:
                new_acc_var = old_acc_var.split(old_acc_str)[1]
                self.username_var.set(f"{shared.transl('帳號')}->{new_acc_var}")

            old_app_var = self.serverid_var.get()
            if "->" in old_app_var:
                new_app_var = old_app_var.split(old_app_str)[1]
                self.serverid_var.set(f"{shared.transl('應用')}->{new_app_var}")

            # 後端數據更新
            self.init_error_rule()

    def file_merge(self):
        if not shared.save_path.exists():
            messagebox.showwarning(
                title=shared.transl("獲取失敗"),
                message=shared.transl("沒有可整合的檔案"),
                parent=self,
            )
            return

        self.language_menu.config(state="disabled")  # 鎖定語言變更

        merge_window = tk.Toplevel(self)
        merge_window.title(shared.transl("檔案整合"))
        merge_window.configure(bg=self.primary_color)

        try:
            merge_window.iconbitmap(shared.icon_ico)
        except Exception as e:
            logging.info(e)

        self.update_idletasks()

        width = 500
        height = 550

        main_window_x = self.winfo_x()
        main_window_y = self.winfo_y()
        main_window_width = self.winfo_width()
        main_window_height = self.winfo_height()

        position_x = main_window_x + (main_window_width // 2) - (width // 2)
        position_y = main_window_y + (main_window_height // 2) - (height // 2)

        merge_window.geometry(f"{width}x{height}+{position_x}+{position_y}")
        merge_window.minsize(400, 450)

        tip_frame = tk.Frame(merge_window, bg=self.primary_color)
        tip_frame.pack(fill="x", padx=10, pady=10)

        tip = tk.Label(
            tip_frame,
            text=shared.transl("選擇整合的類型"),
            font=("Microsoft JhengHei", 18, "bold"),
            bg=self.primary_color,
            fg=self.text_color,
        )
        tip.pack()

        display_frame = tk.Frame(merge_window, bg=self.primary_color)
        display_frame.pack(fill="both", expand=True, padx=10, pady=10)

        output_frame = tk.Frame(merge_window, bg=self.primary_color)
        output_frame.pack(fill="x")

        scroll_y = tk.Scrollbar(display_frame, orient="vertical")
        scroll_y.pack(side="right", fill="y")

        style = ttk.Style()
        style.configure(
            "Custom.Treeview",
            font=("Microsoft JhengHei", 14, "bold"),
            foreground=self.text_color,
            background=self.consolo_color,
            rowheight=30,
        )
        style.configure(
            "Custom.Treeview.Heading",
            font=("Microsoft JhengHei", 16, "bold"),
            foreground="#0066CC",
        )

        treeview = ttk.Treeview(
            display_frame,
            columns=("Type", "Count"),
            show="headings",
            yscrollcommand=scroll_y.set,
            cursor="hand2",
            style="Custom.Treeview",
        )
        treeview.heading("Type", text=shared.transl("檔案類型"))
        treeview.heading("Count", text=shared.transl("檔案數量"))
        treeview.column("Type", anchor="center")
        treeview.column("Count", anchor="center")

        scroll_y.config(command=treeview.yview)
        treeview.pack(fill="both", expand=True)

        # 事件與排程狀態
        data_table = {}
        event_queue = queue.SimpleQueue()

        refresh_job = None
        poll_job = None
        closing = False

        debounce_ms = 150
        poll_interval_ms = 50

        # 更新 Treeview
        def refresh_treeview():
            nonlocal data_table, refresh_job

            refresh_job = None

            if closing:
                return

            data_table = get_ext_groups(
                shared.save_path,
                {shared.integrate_folder, shared.current_task_name},
            )

            for item in treeview.get_children():
                treeview.delete(item)

            for key, value in data_table.items():
                treeview.insert("", "end", values=(key, len(value)))

        # Watchdog 事件回調
        def file_changed(event):
            event_queue.put(None)

        event_handler = FileSystemEventHandler()
        event_handler.on_any_event = file_changed

        observer = Observer()
        observer.schedule(event_handler, str(shared.save_path), recursive=True)

        # 主執行緒輪詢 Queue
        # 收到事件後重新安排 Debounce
        def poll_file_changes():
            nonlocal refresh_job, poll_job

            if closing:
                return

            changed = False

            # 取出目前累積的所有事件
            while True:
                try:
                    event_queue.get_nowait()
                    changed = True
                except queue.Empty:
                    break

            if changed:
                # 取消舊排程，重新計算防抖時間
                if refresh_job is not None:
                    merge_window.after_cancel(refresh_job)

                refresh_job = merge_window.after(debounce_ms, refresh_treeview)

            # 持續檢查事件佇列
            poll_job = merge_window.after(poll_interval_ms, poll_file_changes)

        # 關閉視窗
        def merge_window_close():
            nonlocal refresh_job, poll_job, closing

            if closing:
                return

            closing = True

            # 取消 Tkinter 排程
            if refresh_job is not None:
                merge_window.after_cancel(refresh_job)
                refresh_job = None

            if poll_job is not None:
                merge_window.after_cancel(poll_job)
                poll_job = None

            # 恢復主視窗語言
            self.language_menu.config(state="readonly")
            merge_window.destroy()

            # 背景停止並等待資源釋放
            def stop_observer():
                observer.stop()
                observer.join()

            threading.Thread(target=stop_observer, daemon=True).start()

        # 執行檔案移動
        def move_trigger():
            selected_items = treeview.selection()

            if not selected_items:
                messagebox.showwarning(
                    title=shared.transl("操作提示"),
                    message=shared.transl("請選擇要整合的類型"),
                    parent=merge_window,
                )
                return

            selected = [treeview.item(item, "values")[0] for item in selected_items]

            confirm = messagebox.askquestion(
                shared.transl("操作確認"),
                f"{shared.transl('整合以下類型的檔案')}?\n\n{selected}",
                parent=merge_window,
            )

            if confirm != "yes":
                return

            def merge_success_show(merge_path):
                messagebox.showinfo(
                    title=shared.transl("操作完成"),
                    message=f"{shared.transl('檔案整合完成')}\n{merge_path}",
                    parent=merge_window,
                )

            shared.msg.connect(merge_success_show, once=True)

            self.move_files(data_table, selected)

        output_button = tk.Button(
            output_frame,
            text=shared.transl("整合輸出"),
            font=("Microsoft JhengHei", 12, "bold"),
            borderwidth=2,
            cursor="hand2",
            relief="raised",
            bg=self.secondary_color,
            fg=self.text_color,
            command=move_trigger,
        )
        output_button.pack(pady=(5, 15))

        # 先啟動 Watchdog，避免初次掃描期間發生的變更被漏掉
        observer.start()

        # 初次取得資料
        refresh_treeview()

        # 啟動主執行緒事件輪詢
        poll_job = merge_window.after(poll_interval_ms, poll_file_changes)

        merge_window.protocol("WM_DELETE_WINDOW", merge_window_close)
