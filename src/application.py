import gi

gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')

from gi.repository import Adw, Gio, GLib, Gtk, Gdk

from .window import CodebuffIdeWindow
from .preferences import PreferencesWindow


class CodebuffIdeApplication(Adw.Application):
    def __init__(self, version):
        super().__init__(
            application_id='net.bloupla.codebuffide',
            flags=Gio.ApplicationFlags.HANDLES_OPEN
        )
        self.version = version
        self.set_resource_base_path('/net/bloupla/codebuffide')

    def do_startup(self):
        Adw.Application.do_startup(self)
        self._setup_actions()
        self._load_css()
        self._apply_color_scheme()
    
    def _apply_color_scheme(self):
        settings = Gio.Settings.new('net.bloupla.codebuffide')
        color_scheme = settings.get_string('color-scheme')
        style_manager = Adw.StyleManager.get_default()
        
        if color_scheme == 'light':
            style_manager.set_color_scheme(Adw.ColorScheme.FORCE_LIGHT)
        elif color_scheme == 'dark':
            style_manager.set_color_scheme(Adw.ColorScheme.FORCE_DARK)
        else:
            style_manager.set_color_scheme(Adw.ColorScheme.DEFAULT)

    def do_activate(self):
        win = self.props.active_window
        if not win:
            win = CodebuffIdeWindow(application=self)
        win.present()

    def do_open(self, files, n_files, hint):
        self.do_activate()
        win = self.props.active_window
        if win and files:
            win.open_path(files[0].get_path())

    def _setup_actions(self):
        actions = [
            ('quit', self._on_quit),
            ('about', self._on_about),
            ('preferences', self._on_preferences),
        ]
        
        for name, callback in actions:
            action = Gio.SimpleAction.new(name, None)
            action.connect('activate', callback)
            self.add_action(action)

        self.set_accels_for_action('app.quit', ['<Control>q'])
        self.set_accels_for_action('win.open-folder', ['<Control>o'])
        self.set_accels_for_action('win.new-file', ['<Control>n'])
        self.set_accels_for_action('win.save-file', ['<Control>s'])

    def _load_css(self):
        css_provider = Gtk.CssProvider()
        css_provider.load_from_resource('/net/bloupla/codebuffide/style.css')
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(),
            css_provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

    def _on_quit(self, action, param):
        self.quit()

    def _on_about(self, action, param):
        about = Adw.AboutWindow(
            transient_for=self.props.active_window,
            application_name='Codebuff IDE',
            application_icon='net.bloupla.codebuffide',
            developer_name='Codebuff',
            version=self.version,
            developers=['Codebuff Team'],
            copyright='© 2024 Codebuff',
            website='https://codebuff.com',
            issue_url='https://github.com/codebuff/ide/issues',
            license_type=Gtk.License.GPL_3_0,
            comments='AI-powered IDE with Codebuff integration'
        )
        about.present()

    def _on_preferences(self, action, param):
        prefs = PreferencesWindow(transient_for=self.props.active_window)
        prefs.present()
