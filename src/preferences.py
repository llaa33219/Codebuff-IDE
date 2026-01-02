import gi

gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')

from gi.repository import Adw, Gtk, Gio


class PreferencesWindow(Adw.PreferencesWindow):
    __gtype_name__ = 'PreferencesWindow'

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        self.settings = Gio.Settings.new('net.bloupla.codebuffide')
        
        self.set_title('Preferences')
        self.set_default_size(600, 500)
        
        self._setup_appearance_page()
        self._setup_editor_page()
        self._setup_terminal_page()

    def _setup_appearance_page(self):
        page = Adw.PreferencesPage()
        page.set_title('Appearance')
        page.set_icon_name('applications-graphics-symbolic')
        
        # Theme group
        theme_group = Adw.PreferencesGroup()
        theme_group.set_title('Theme')
        theme_group.set_description('Application color scheme')
        
        theme_row = Adw.ComboRow()
        theme_row.set_title('Color Scheme')
        theme_row.set_subtitle('Choose between light and dark mode')
        
        theme_model = Gtk.StringList.new(['System', 'Light', 'Dark'])
        theme_row.set_model(theme_model)
        
        # Load current setting
        current_scheme = self.settings.get_string('color-scheme')
        if current_scheme == 'default':
            theme_row.set_selected(0)
        elif current_scheme == 'light':
            theme_row.set_selected(1)
        else:
            theme_row.set_selected(2)
        
        theme_row.connect('notify::selected', self._on_theme_changed)
        theme_group.add(theme_row)
        page.add(theme_group)
        
        # Window group
        group = Adw.PreferencesGroup()
        group.set_title('Window')
        group.set_description('Window appearance settings')
        
        sidebar_row = Adw.SwitchRow()
        sidebar_row.set_title('Show Sidebar')
        sidebar_row.set_subtitle('Show the file browser sidebar')
        self.settings.bind('sidebar-visible', sidebar_row, 'active', Gio.SettingsBindFlags.DEFAULT)
        group.add(sidebar_row)
        
        terminal_row = Adw.SwitchRow()
        terminal_row.set_title('Show Terminal')
        terminal_row.set_subtitle('Show the terminal panel')
        self.settings.bind('terminal-visible', terminal_row, 'active', Gio.SettingsBindFlags.DEFAULT)
        group.add(terminal_row)
        
        chat_row = Adw.SwitchRow()
        chat_row.set_title('Show Chat Panel')
        chat_row.set_subtitle('Show the Codebuff chat panel')
        self.settings.bind('chat-panel-visible', chat_row, 'active', Gio.SettingsBindFlags.DEFAULT)
        group.add(chat_row)
        
        page.add(group)
        self.add(page)
    
    def _on_theme_changed(self, row, param):
        selected = row.get_selected()
        style_manager = Adw.StyleManager.get_default()
        
        if selected == 0:  # System
            style_manager.set_color_scheme(Adw.ColorScheme.DEFAULT)
            self.settings.set_string('color-scheme', 'default')
        elif selected == 1:  # Light
            style_manager.set_color_scheme(Adw.ColorScheme.FORCE_LIGHT)
            self.settings.set_string('color-scheme', 'light')
        else:  # Dark
            style_manager.set_color_scheme(Adw.ColorScheme.FORCE_DARK)
            self.settings.set_string('color-scheme', 'dark')

    def _setup_editor_page(self):
        page = Adw.PreferencesPage()
        page.set_title('Editor')
        page.set_icon_name('text-editor-symbolic')
        
        group = Adw.PreferencesGroup()
        group.set_title('Text Editing')
        group.set_description('Editor behavior settings')
        
        info_row = Adw.ActionRow()
        info_row.set_title('Editor Settings')
        info_row.set_subtitle('More editor settings coming soon')
        group.add(info_row)
        
        page.add(group)
        self.add(page)

    def _setup_terminal_page(self):
        page = Adw.PreferencesPage()
        page.set_title('Terminal')
        page.set_icon_name('utilities-terminal-symbolic')
        
        group = Adw.PreferencesGroup()
        group.set_title('Terminal Settings')
        group.set_description('Configure the integrated terminal')
        
        info_row = Adw.ActionRow()
        info_row.set_title('Terminal Settings')
        info_row.set_subtitle('More terminal settings coming soon')
        group.add(info_row)
        
        page.add(group)
        self.add(page)
