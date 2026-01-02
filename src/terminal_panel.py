import gi
import os
import subprocess

gi.require_version('Gtk', '4.0')
gi.require_version('Vte', '3.91')

from gi.repository import Gtk, Vte, GLib, Pango, Gdk, Adw


class TerminalPanel(Gtk.Box):
    __gtype_name__ = 'TerminalPanel'

    def __init__(self, working_directory=None):
        super().__init__(orientation=Gtk.Orientation.VERTICAL)
        self.set_vexpand(True)
        self.set_hexpand(True)
        
        self.working_directory = working_directory or GLib.get_home_dir()
        self.terminals = []
        self.codebuff_installed = None
        
        self._setup_ui()
        self._add_terminal()

    def _setup_ui(self):
        header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        header.add_css_class('panel-header')
        
        label = Gtk.Label(label='Terminal')
        label.set_hexpand(True)
        label.set_xalign(0)
        header.append(label)

        new_term_btn = Gtk.Button(icon_name='tab-new-symbolic')
        new_term_btn.add_css_class('flat')
        new_term_btn.set_tooltip_text('New Terminal')
        new_term_btn.connect('clicked', lambda b: self._add_terminal())
        header.append(new_term_btn)

        new_codebuff_btn = Gtk.Button(icon_name='user-available-symbolic')
        new_codebuff_btn.add_css_class('flat')
        new_codebuff_btn.set_tooltip_text('New Codebuff Terminal')
        new_codebuff_btn.connect('clicked', lambda b: self._add_codebuff_terminal())
        header.append(new_codebuff_btn)
        
        self.append(header)

        self.notebook = Gtk.Notebook()
        self.notebook.set_scrollable(True)
        self.notebook.set_vexpand(True)
        self.append(self.notebook)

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

    def _create_terminal(self):
        terminal = Vte.Terminal()
        terminal.set_scroll_on_output(True)
        terminal.set_scroll_on_keystroke(True)
        terminal.set_scrollback_lines(10000)
        
        font_desc = Pango.FontDescription.from_string('Monospace 11')
        terminal.set_font(font_desc)

        self._apply_terminal_theme(terminal)
        
        return terminal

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
        for term_info in self.terminals:
            if 'terminal' in term_info:
                self._apply_terminal_theme(term_info['terminal'])

    def _spawn_shell(self, terminal, command=None):
        if self._is_flatpak():
            argv = ['flatpak-spawn', '--host', '--env=TERM=xterm-256color']
            if self.working_directory:
                argv.extend(['--directory=' + self.working_directory])
            if command:
                argv.extend(['bash', '-c', command])
            else:
                argv.append('bash')
        else:
            argv = ['/bin/bash']
            if command:
                argv = ['/bin/bash', '-c', command]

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

    def _add_terminal(self):
        terminal = self._create_terminal()
        
        scrolled = Gtk.ScrolledWindow()
        scrolled.set_child(terminal)
        scrolled.set_vexpand(True)
        
        tab_label = self._create_tab_label('bash', scrolled)
        
        self.notebook.append_page(scrolled, tab_label)
        self.terminals.append({'terminal': terminal, 'scrolled': scrolled})
        
        self._spawn_shell(terminal)
        
        page_num = self.notebook.page_num(scrolled)
        self.notebook.set_current_page(page_num)

    def _add_codebuff_terminal(self):
        if not self._check_codebuff_installed():
            self._show_install_prompt()
            return

        terminal = self._create_terminal()
        
        scrolled = Gtk.ScrolledWindow()
        scrolled.set_child(terminal)
        scrolled.set_vexpand(True)
        
        tab_label = self._create_tab_label('Codebuff', scrolled)
        
        self.notebook.append_page(scrolled, tab_label)
        self.terminals.append({'terminal': terminal, 'scrolled': scrolled, 'is_codebuff': True})
        
        self._spawn_shell(terminal, 'codebuff')
        
        page_num = self.notebook.page_num(scrolled)
        self.notebook.set_current_page(page_num)

    def _show_install_prompt(self):
        install_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        install_box.set_valign(Gtk.Align.CENTER)
        install_box.set_halign(Gtk.Align.CENTER)
        install_box.set_margin_top(24)
        install_box.set_margin_bottom(24)
        install_box.set_margin_start(24)
        install_box.set_margin_end(24)

        warning_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        warning_box.add_css_class('install-warning')
        
        icon = Gtk.Image.new_from_icon_name('dialog-warning-symbolic')
        icon.set_pixel_size(48)
        warning_box.append(icon)
        
        title = Gtk.Label(label='Codebuff is not installed')
        title.add_css_class('title-2')
        warning_box.append(title)
        
        desc = Gtk.Label(label='Codebuff is required for AI assistance.\nInstall it using npm:')
        desc.set_justify(Gtk.Justification.CENTER)
        warning_box.append(desc)
        
        code_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        code_box.set_halign(Gtk.Align.CENTER)
        
        code_label = Gtk.Label(label='npm install -g codebuff')
        code_label.add_css_class('monospace')
        code_label.set_selectable(True)
        code_box.append(code_label)
        
        warning_box.append(code_box)
        
        install_box.append(warning_box)

        btn_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        btn_box.set_halign(Gtk.Align.CENTER)
        
        install_btn = Gtk.Button(label='Install Now')
        install_btn.add_css_class('suggested-action')
        install_btn.connect('clicked', self._on_install_codebuff)
        btn_box.append(install_btn)
        
        terminal_btn = Gtk.Button(label='Open Terminal')
        terminal_btn.connect('clicked', lambda b: self._add_terminal())
        btn_box.append(terminal_btn)
        
        install_box.append(btn_box)

        tab_label = self._create_tab_label('Codebuff', install_box)
        self.notebook.append_page(install_box, tab_label)
        self.terminals.append({'widget': install_box, 'is_install_prompt': True})
        
        page_num = self.notebook.page_num(install_box)
        self.notebook.set_current_page(page_num)

    def _on_install_codebuff(self, button):
        current_page = self.notebook.get_current_page()
        if current_page >= 0:
            child = self.notebook.get_nth_page(current_page)
            self.notebook.remove_page(current_page)
            
            for i, t in enumerate(self.terminals):
                if t.get('widget') == child:
                    self.terminals.pop(i)
                    break

        terminal = self._create_terminal()
        
        scrolled = Gtk.ScrolledWindow()
        scrolled.set_child(terminal)
        scrolled.set_vexpand(True)
        
        tab_label = self._create_tab_label('Installing...', scrolled)
        
        self.notebook.append_page(scrolled, tab_label)
        self.terminals.append({'terminal': terminal, 'scrolled': scrolled})
        
        self._spawn_shell(terminal, 'npm install -g codebuff && echo "\\n\\nCodebuff installed! Run codebuff to start." && codebuff')
        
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
        close_btn.connect('clicked', lambda b: self._close_tab_by_widget(scrolled_widget))
        box.append(close_btn)
        
        return box

    def _close_tab_by_widget(self, widget):
        page_num = self.notebook.page_num(widget)
        if page_num >= 0:
            self.notebook.remove_page(page_num)
        
        for i, term_info in enumerate(self.terminals):
            w = term_info.get('scrolled') or term_info.get('widget')
            if w == widget:
                self.terminals.pop(i)
                break

    def set_working_directory(self, path):
        self.working_directory = path
