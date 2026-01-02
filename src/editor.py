import gi
import os

gi.require_version('Gtk', '4.0')
gi.require_version('GtkSource', '5')

from gi.repository import Gtk, GtkSource, Gio, GLib, GObject, Pango, Adw


class Editor(Gtk.Box):
    __gtype_name__ = 'Editor'
    
    __gsignals__ = {
        'cursor-moved': (GObject.SignalFlags.RUN_FIRST, None, (int, int)),
    }

    def __init__(self):
        super().__init__(orientation=Gtk.Orientation.VERTICAL)
        self.set_vexpand(True)
        self.set_hexpand(True)
        
        self.current_file = None
        self.tabs = {}
        
        self._setup_ui()

    def _setup_ui(self):
        self.tab_bar = Gtk.Notebook()
        self.tab_bar.set_scrollable(True)
        self.tab_bar.connect('switch-page', self._on_switch_page)
        self.append(self.tab_bar)

        self._show_welcome()

    def _show_welcome(self):
        welcome_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        welcome_box.set_valign(Gtk.Align.CENTER)
        welcome_box.set_halign(Gtk.Align.CENTER)
        welcome_box.set_margin_top(48)
        welcome_box.set_margin_bottom(48)
        
        icon = Gtk.Image.new_from_resource('/net/bloupla/codebuffide/full-logo.svg')
        icon.set_pixel_size(640)
        welcome_box.append(icon)
        
        label = Gtk.Label(label='Welcome to Codebuff IDE')
        label.add_css_class('welcome-label')
        welcome_box.append(label)
        
        hint = Gtk.Label(label='Open a folder or file to get started')
        hint.add_css_class('dim-label')
        welcome_box.append(hint)
        
        # Wrap in ScrolledWindow like other editor tabs
        scrolled = Gtk.ScrolledWindow()
        scrolled.set_child(welcome_box)
        scrolled.set_vexpand(True)
        scrolled.set_hexpand(True)
        
        self.welcome_page = scrolled
        self.tab_bar.append_page(scrolled, Gtk.Label(label='Welcome'))

    def _create_source_view(self):
        source_view = GtkSource.View()
        source_view.set_show_line_numbers(True)
        source_view.set_highlight_current_line(True)
        source_view.set_auto_indent(True)
        source_view.set_indent_on_tab(True)
        source_view.set_tab_width(4)
        source_view.set_insert_spaces_instead_of_tabs(True)
        source_view.set_smart_backspace(True)
        source_view.set_monospace(True)
        
        source_view.add_css_class('editor-view')

        buffer = source_view.get_buffer()
        buffer.connect('notify::cursor-position', self._on_cursor_position_changed)

        self._apply_editor_theme(source_view)

        scrolled = Gtk.ScrolledWindow()
        scrolled.set_vexpand(True)
        scrolled.set_hexpand(True)
        scrolled.set_child(source_view)
        
        # Create minimap
        source_map = GtkSource.Map()
        source_map.set_view(source_view)
        source_map.set_size_request(100, -1)
        source_map.add_css_class('source-map')
        
        # Container with editor and minimap
        editor_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        editor_box.append(scrolled)
        editor_box.append(source_map)
        
        return editor_box, source_view

    def _apply_editor_theme(self, source_view):
        buffer = source_view.get_buffer()
        style_manager = Adw.StyleManager.get_default()
        scheme_manager = GtkSource.StyleSchemeManager.get_default()
        
        if style_manager.get_dark():
            scheme = scheme_manager.get_scheme('Adwaita-dark')
        else:
            scheme = scheme_manager.get_scheme('Adwaita')
        
        if scheme:
            buffer.set_style_scheme(scheme)

    def update_theme(self):
        for path, tab_info in self.tabs.items():
            self._apply_editor_theme(tab_info['source_view'])

    def open_file(self, path):
        if path in self.tabs:
            page_num = self.tab_bar.page_num(self.tabs[path]['scrolled'])
            self.tab_bar.set_current_page(page_num)
            return

        try:
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
        except Exception as e:
            dialog = Gtk.AlertDialog()
            dialog.set_message(f'Failed to open file: {e}')
            dialog.show(self.get_root())
            return

        editor_box, source_view = self._create_source_view()
        buffer = source_view.get_buffer()
        buffer.set_text(content)

        lang_manager = GtkSource.LanguageManager.get_default()
        language = lang_manager.guess_language(path, None)
        if language:
            buffer.set_language(language)
        buffer.set_highlight_syntax(True)

        buffer.place_cursor(buffer.get_start_iter())

        tab_label = self._create_tab_label(os.path.basename(path), path)
        
        if self.welcome_page:
            page_num = self.tab_bar.page_num(self.welcome_page)
            if page_num >= 0:
                self.tab_bar.remove_page(page_num)
            self.welcome_page = None

        self.tab_bar.append_page(editor_box, tab_label)
        self.tab_bar.set_tab_reorderable(editor_box, True)
        
        self.tabs[path] = {
            'scrolled': editor_box,
            'source_view': source_view,
            'buffer': buffer,
            'path': path
        }
        
        page_num = self.tab_bar.page_num(editor_box)
        self.tab_bar.set_current_page(page_num)
        
        self.current_file = path

    def _create_tab_label(self, name, path):
        box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
        
        label = Gtk.Label(label=name)
        box.append(label)
        
        close_btn = Gtk.Button()
        close_btn.set_icon_name('window-close-symbolic')
        close_btn.add_css_class('flat')
        close_btn.add_css_class('circular')
        close_btn.connect('clicked', lambda b: self._close_tab(path))
        box.append(close_btn)
        
        return box

    def _close_tab(self, path):
        if path not in self.tabs:
            return
            
        tab_info = self.tabs[path]
        page_num = self.tab_bar.page_num(tab_info['scrolled'])
        if page_num >= 0:
            self.tab_bar.remove_page(page_num)
        
        del self.tabs[path]
        
        if not self.tabs:
            self._show_welcome()

    def new_file(self):
        editor_box, source_view = self._create_source_view()
        
        untitled_num = 1
        while f'Untitled-{untitled_num}' in self.tabs:
            untitled_num += 1
        
        name = f'Untitled-{untitled_num}'
        tab_label = self._create_tab_label(name, name)
        
        if self.welcome_page:
            page_num = self.tab_bar.page_num(self.welcome_page)
            if page_num >= 0:
                self.tab_bar.remove_page(page_num)
            self.welcome_page = None

        self.tab_bar.append_page(editor_box, tab_label)
        
        self.tabs[name] = {
            'scrolled': editor_box,
            'source_view': source_view,
            'buffer': source_view.get_buffer(),
            'path': None
        }
        
        page_num = self.tab_bar.page_num(editor_box)
        self.tab_bar.set_current_page(page_num)

    def save_file(self):
        current_page = self.tab_bar.get_current_page()
        if current_page < 0:
            return
            
        for path, tab_info in self.tabs.items():
            if self.tab_bar.page_num(tab_info['scrolled']) == current_page:
                if tab_info['path']:
                    self._save_to_file(tab_info['path'], tab_info['buffer'])
                else:
                    self._save_as_dialog(tab_info)
                break

    def _save_to_file(self, path, buffer):
        start = buffer.get_start_iter()
        end = buffer.get_end_iter()
        content = buffer.get_text(start, end, True)
        
        try:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(content)
        except Exception as e:
            dialog = Gtk.AlertDialog()
            dialog.set_message(f'Failed to save file: {e}')
            dialog.show(self.get_root())

    def _save_as_dialog(self, tab_info):
        dialog = Gtk.FileDialog.new()
        dialog.set_title('Save File')
        dialog.save(self.get_root(), None, lambda d, r: self._on_save_as_response(d, r, tab_info))

    def _on_save_as_response(self, dialog, result, tab_info):
        try:
            file = dialog.save_finish(result)
            if file:
                path = file.get_path()
                self._save_to_file(path, tab_info['buffer'])
                tab_info['path'] = path
        except GLib.Error:
            pass

    def _on_switch_page(self, notebook, page, page_num):
        for path, tab_info in self.tabs.items():
            if tab_info['scrolled'] == page:
                self.current_file = tab_info['path']
                break

    def _on_cursor_position_changed(self, buffer, param):
        cursor_mark = buffer.get_insert()
        cursor_iter = buffer.get_iter_at_mark(cursor_mark)
        line = cursor_iter.get_line() + 1
        column = cursor_iter.get_line_offset() + 1
        self.emit('cursor-moved', line, column)
