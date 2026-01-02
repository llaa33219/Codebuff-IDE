import gi

gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')

from gi.repository import Adw, Gio, GLib, Gtk, Gdk

from .editor import Editor
from .terminal_panel import TerminalPanel
from .chat_panel import ChatPanel
from .file_browser import FileBrowser


@Gtk.Template(resource_path='/net/bloupla/codebuffide/window.ui')
class CodebuffIdeWindow(Adw.ApplicationWindow):
    __gtype_name__ = 'CodebuffIdeWindow'

    main_paned = Gtk.Template.Child()
    content_chat_paned = Gtk.Template.Child()
    editor_terminal_paned = Gtk.Template.Child()
    sidebar_box = Gtk.Template.Child()
    editor_area = Gtk.Template.Child()
    terminal_area = Gtk.Template.Child()
    chat_area = Gtk.Template.Child()
    status_label = Gtk.Template.Child()
    position_label = Gtk.Template.Child()
    sidebar_toggle = Gtk.Template.Child()
    terminal_toggle = Gtk.Template.Child()
    chat_panel_toggle = Gtk.Template.Child()
    open_folder_button = Gtk.Template.Child()

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        self.current_directory = GLib.get_home_dir()
        self.settings = Gio.Settings.new('net.bloupla.codebuffide')
        
        self._setup_actions()
        self._setup_components()
        self._connect_signals()
        self._restore_state()

    def _setup_actions(self):
        actions = [
            ('open-folder', self._on_open_folder),
            ('new-file', self._on_new_file),
            ('save-file', self._on_save_file),
        ]
        
        for name, callback in actions:
            action = Gio.SimpleAction.new(name, None)
            action.connect('activate', callback)
            self.add_action(action)

    def _setup_components(self):
        self.file_browser = FileBrowser()
        self.file_browser.connect('file-selected', self._on_file_selected)
        self.sidebar_box.append(self.file_browser)

        self.editor = Editor()
        self.editor.connect('cursor-moved', self._on_cursor_moved)
        self.editor_area.append(self.editor)

        self.terminal_panel = TerminalPanel(working_directory=self.current_directory)
        self.terminal_area.append(self.terminal_panel)

        self.chat_panel = ChatPanel(working_directory=self.current_directory)
        self.chat_area.append(self.chat_panel)

    def _connect_signals(self):
        self.sidebar_toggle.connect('toggled', self._on_sidebar_toggle)
        self.terminal_toggle.connect('toggled', self._on_terminal_toggle)
        self.chat_panel_toggle.connect('toggled', self._on_chat_panel_toggle)
        self.open_folder_button.connect('clicked', lambda b: self._on_open_folder(None, None))
        
        self.connect('close-request', self._on_close_request)
        
        # Listen for theme changes
        style_manager = Adw.StyleManager.get_default()
        style_manager.connect('notify::dark', self._on_theme_changed)

    def _restore_state(self):
        width = self.settings.get_int('window-width')
        height = self.settings.get_int('window-height')
        self.set_default_size(width, height)
        
        if self.settings.get_boolean('window-maximized'):
            self.maximize()

        last_dir = self.settings.get_string('last-directory')
        if last_dir:
            self.open_path(last_dir)

    def _on_close_request(self, window):
        self.settings.set_int('window-width', self.get_width())
        self.settings.set_int('window-height', self.get_height())
        self.settings.set_boolean('window-maximized', self.is_maximized())
        self.settings.set_string('last-directory', self.current_directory)
        return False

    def _on_sidebar_toggle(self, button):
        visible = button.get_active()
        self.sidebar_box.set_visible(visible)
        self.settings.set_boolean('sidebar-visible', visible)

    def _on_terminal_toggle(self, button):
        visible = button.get_active()
        self.terminal_area.set_visible(visible)
        self.settings.set_boolean('terminal-visible', visible)

    def _on_chat_panel_toggle(self, button):
        visible = button.get_active()
        self.chat_area.set_visible(visible)
        self.settings.set_boolean('chat-panel-visible', visible)

    def _on_open_folder(self, action, param):
        dialog = Gtk.FileDialog.new()
        dialog.set_title('Open Folder')
        dialog.select_folder(self, None, self._on_folder_selected)

    def _on_folder_selected(self, dialog, result):
        try:
            folder = dialog.select_folder_finish(result)
            if folder:
                self.open_path(folder.get_path())
        except GLib.Error:
            pass

    def open_path(self, path):
        import os
        if os.path.isdir(path):
            self.current_directory = path
            self.file_browser.set_directory(path)
            self.terminal_panel.set_working_directory(path)
            self.chat_panel.set_working_directory(path)
            self.set_title(f'Codebuff IDE - {os.path.basename(path)}')
            self.status_label.set_text(f'Opened: {path}')
        elif os.path.isfile(path):
            self.editor.open_file(path)
            self.current_directory = os.path.dirname(path)

    def _on_file_selected(self, file_browser, path):
        self.editor.open_file(path)

    def _on_new_file(self, action, param):
        self.editor.new_file()

    def _on_save_file(self, action, param):
        self.editor.save_file()

    def _on_cursor_moved(self, editor, line, column):
        self.position_label.set_text(f'Ln {line}, Col {column}')

    def _on_theme_changed(self, style_manager, param):
        self.editor.update_theme()
        self.terminal_panel.update_theme()
        self.chat_panel.update_theme()
