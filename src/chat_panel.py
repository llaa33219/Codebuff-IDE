import gi
import os
import subprocess

gi.require_version('Gtk', '4.0')
gi.require_version('Vte', '3.91')

from gi.repository import Gtk, Vte, GLib, Pango, Gdk, Adw


class ChatPanel(Gtk.Box):
    __gtype_name__ = 'ChatPanel'

    def __init__(self, working_directory=None):
        super().__init__(orientation=Gtk.Orientation.VERTICAL)
        self.set_vexpand(True)
        self.set_hexpand(True)
        
        self.working_directory = working_directory or GLib.get_home_dir()
        self.chat_sessions = []
        self.codebuff_installed = None
        
        self._setup_ui()

    def _setup_ui(self):
        self.notebook = Gtk.Notebook()
        self.notebook.set_scrollable(True)
        self.notebook.set_vexpand(True)
        self.notebook.set_hexpand(True)
        self.notebook.set_show_tabs(True)
        
        # Add + button to notebook action area
        new_chat_btn = Gtk.Button()
        new_chat_btn.set_icon_name('list-add-symbolic')
        new_chat_btn.add_css_class('flat')
        new_chat_btn.set_tooltip_text('New Chat')
        new_chat_btn.connect('clicked', self._on_new_chat)
        self.notebook.set_action_widget(new_chat_btn, Gtk.PackType.END)
        
        self.append(self.notebook)

        self._add_welcome_page()

    def _is_flatpak(self):
        return os.path.exists('/.flatpak-info')

    def _check_codebuff_installed(self):
        if self.codebuff_installed is not None:
            return self.codebuff_installed
        
        try:
            if self._is_flatpak():
                result = subprocess.run(
                    ['flatpak-spawn', '--host', 'which', 'codebuff'],
                    capture_output=True,
                    timeout=5
                )
            else:
                result = subprocess.run(
                    ['which', 'codebuff'],
                    capture_output=True,
                    timeout=5
                )
            self.codebuff_installed = result.returncode == 0
        except Exception:
            self.codebuff_installed = False
        
        return self.codebuff_installed

    def _add_welcome_page(self):
        welcome_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
        welcome_box.set_valign(Gtk.Align.CENTER)
        welcome_box.set_halign(Gtk.Align.CENTER)
        welcome_box.set_margin_top(24)
        welcome_box.set_margin_bottom(24)
        welcome_box.set_margin_start(24)
        welcome_box.set_margin_end(24)

        icon = Gtk.Image.new_from_resource('/net/bloupla/codebuffide/icon.svg')
        icon.set_pixel_size(64)
        welcome_box.append(icon)

        title = Gtk.Label(label='Codebuff')
        title.add_css_class('title-1')
        welcome_box.append(title)

        desc = Gtk.Label(label='AI multi agent coding assistant\nClick "New Chat" to start a conversation')
        desc.set_justify(Gtk.Justification.CENTER)
        desc.add_css_class('dim-label')
        welcome_box.append(desc)

        start_btn = Gtk.Button(label='Start New Chat')
        start_btn.add_css_class('suggested-action')
        start_btn.add_css_class('pill')
        start_btn.connect('clicked', self._on_new_chat)
        welcome_box.append(start_btn)

        self.welcome_page = welcome_box
        self.notebook.append_page(welcome_box, Gtk.Label(label='Welcome'))

    def _on_new_chat(self, button):
        if not self._check_codebuff_installed():
            self._show_install_prompt()
            return

        self._start_codebuff_session()

    def _start_codebuff_session(self):
        if self.welcome_page:
            page_num = self.notebook.page_num(self.welcome_page)
            if page_num >= 0:
                self.notebook.remove_page(page_num)
            self.welcome_page = None

        terminal = Vte.Terminal()
        terminal.set_scroll_on_output(True)
        terminal.set_scroll_on_keystroke(True)
        terminal.set_scrollback_lines(10000)
        terminal.set_vexpand(True)
        terminal.set_hexpand(True)
        
        font_desc = Pango.FontDescription.from_string('Monospace 10')
        terminal.set_font(font_desc)

        self._apply_terminal_theme(terminal)

        scrolled = Gtk.ScrolledWindow()
        scrolled.set_child(terminal)
        scrolled.set_vexpand(True)
        scrolled.set_hexpand(True)
        scrolled.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)

        session_num = len(self.chat_sessions) + 1
        tab_label = self._create_tab_label(f'Chat {session_num}', scrolled)

        self.notebook.append_page(scrolled, tab_label)
        self.chat_sessions.append({
            'terminal': terminal,
            'scrolled': scrolled,
            'session_num': session_num
        })

        self._spawn_codebuff(terminal)

        page_num = self.notebook.page_num(scrolled)
        self.notebook.set_current_page(page_num)

    def _spawn_codebuff(self, terminal):
        if self._is_flatpak():
            argv = ['flatpak-spawn', '--host', '--env=TERM=xterm-256color']
            if self.working_directory:
                argv.extend(['--directory=' + self.working_directory])
            argv.append('codebuff')
        else:
            argv = ['codebuff']

        terminal.spawn_async(
            Vte.PtyFlags.DEFAULT,
            self.working_directory if not self._is_flatpak() else None,
            argv,
            ['TERM=xterm-256color'],
            GLib.SpawnFlags.DEFAULT,
            None,
            None,
            -1,
            None,
            None
        )

    def _show_install_prompt(self):
        if self.welcome_page:
            page_num = self.notebook.page_num(self.welcome_page)
            if page_num >= 0:
                self.notebook.remove_page(page_num)
            self.welcome_page = None

        install_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        install_box.set_valign(Gtk.Align.CENTER)
        install_box.set_halign(Gtk.Align.CENTER)
        install_box.set_margin_top(24)
        install_box.set_margin_bottom(24)
        install_box.set_margin_start(24)
        install_box.set_margin_end(24)

        icon = Gtk.Image.new_from_icon_name('dialog-warning-symbolic')
        icon.set_pixel_size(48)
        install_box.append(icon)

        title = Gtk.Label(label='Codebuff Not Installed')
        title.add_css_class('title-2')
        install_box.append(title)

        desc = Gtk.Label(label='Codebuff is required for AI chat.\nInstall it using npm:')
        desc.set_justify(Gtk.Justification.CENTER)
        install_box.append(desc)

        code_frame = Gtk.Frame()
        code_label = Gtk.Label(label='npm install -g codebuff')
        code_label.add_css_class('monospace')
        code_label.set_selectable(True)
        code_label.set_margin_top(8)
        code_label.set_margin_bottom(8)
        code_label.set_margin_start(16)
        code_label.set_margin_end(16)
        code_frame.set_child(code_label)
        install_box.append(code_frame)

        btn_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        btn_box.set_halign(Gtk.Align.CENTER)

        install_btn = Gtk.Button(label='Install Now')
        install_btn.add_css_class('suggested-action')
        install_btn.connect('clicked', self._on_install_codebuff)
        btn_box.append(install_btn)

        install_box.append(btn_box)

        self.install_page = install_box
        self.notebook.append_page(install_box, Gtk.Label(label='Install'))
        page_num = self.notebook.page_num(install_box)
        self.notebook.set_current_page(page_num)

    def _on_install_codebuff(self, button):
        if hasattr(self, 'install_page') and self.install_page:
            page_num = self.notebook.page_num(self.install_page)
            if page_num >= 0:
                self.notebook.remove_page(page_num)
            self.install_page = None

        terminal = Vte.Terminal()
        terminal.set_scroll_on_output(True)
        terminal.set_scroll_on_keystroke(True)
        terminal.set_scrollback_lines(10000)
        terminal.set_vexpand(True)
        terminal.set_hexpand(True)

        font_desc = Pango.FontDescription.from_string('Monospace 10')
        terminal.set_font(font_desc)

        self._apply_terminal_theme(terminal)

        scrolled = Gtk.ScrolledWindow()
        scrolled.set_child(terminal)
        scrolled.set_vexpand(True)
        scrolled.set_hexpand(True)
        scrolled.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)

        tab_label = Gtk.Label(label='Installing...')
        self.notebook.append_page(scrolled, tab_label)

        if self._is_flatpak():
            argv = ['flatpak-spawn', '--host', '--env=TERM=xterm-256color']
            if self.working_directory:
                argv.extend(['--directory=' + self.working_directory])
            argv.extend(['bash', '-c', 'npm install -g codebuff && echo "\\n\\nCodebuff installed successfully!" && codebuff'])
        else:
            argv = ['/bin/bash', '-c', 'npm install -g codebuff && echo "\\n\\nCodebuff installed successfully!" && codebuff']

        terminal.spawn_async(
            Vte.PtyFlags.DEFAULT,
            self.working_directory if not self._is_flatpak() else None,
            argv,
            ['TERM=xterm-256color'],
            GLib.SpawnFlags.DEFAULT,
            None,
            None,
            -1,
            None,
            None
        )

        self.codebuff_installed = None

        page_num = self.notebook.page_num(scrolled)
        self.notebook.set_current_page(page_num)

    def _create_tab_label(self, name, scrolled_widget):
        box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)

        label = Gtk.Label(label=name)
        box.append(label)

        close_btn = Gtk.Button()
        close_btn.set_icon_name('window-close-symbolic')
        close_btn.add_css_class('flat')
        close_btn.add_css_class('circular')
        close_btn.connect('clicked', lambda b: self._close_session_by_widget(scrolled_widget))
        box.append(close_btn)

        return box

    def _close_session_by_widget(self, widget):
        page_num = self.notebook.page_num(widget)
        if page_num >= 0:
            self.notebook.remove_page(page_num)
        
        for i, session in enumerate(self.chat_sessions):
            if session['scrolled'] == widget:
                self.chat_sessions.pop(i)
                break

        if not self.chat_sessions and not self.welcome_page:
            self._add_welcome_page()

    def _apply_terminal_theme(self, terminal):
        style_manager = Adw.StyleManager.get_default()
        
        bg_color = Gdk.RGBA()
        fg_color = Gdk.RGBA()
        
        if style_manager.get_dark():
            bg_color.parse('#1e1e1e')
            fg_color.parse('#d4d4d4')
        else:
            bg_color.parse('#ffffff')
            fg_color.parse('#1e1e1e')
        
        terminal.set_colors(fg_color, bg_color, None)

    def update_theme(self):
        for session in self.chat_sessions:
            if 'terminal' in session:
                self._apply_terminal_theme(session['terminal'])

    def set_working_directory(self, path):
        self.working_directory = path
