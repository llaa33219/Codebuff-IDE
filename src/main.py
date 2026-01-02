import sys
import gi

gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')

from gi.repository import Gio

from .application import CodebuffIdeApplication


def main(version):
    app = CodebuffIdeApplication(version=version)
    return app.run(sys.argv)
