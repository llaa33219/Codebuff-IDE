import gi
import os

gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')

from gi.repository import Gtk, Gio, GLib, GObject, Pango


class FileBrowser(Gtk.Box):
    __gtype_name__ = 'FileBrowser'
    
    __gsignals__ = {
        'file-selected': (GObject.SignalFlags.RUN_FIRST, None, (str,)),
    }

    def __init__(self):
        super().__init__(orientation=Gtk.Orientation.VERTICAL)
        self.set_vexpand(True)
        
        self.current_directory = None
        self._setup_ui()

    def _setup_ui(self):
        header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        header.add_css_class('panel-header')
        
        self.header_label = Gtk.Label(label='Explorer')
        self.header_label.set_hexpand(True)
        self.header_label.set_xalign(0)
        header.append(self.header_label)
        
        refresh_btn = Gtk.Button(icon_name='view-refresh-symbolic')
        refresh_btn.add_css_class('flat')
        refresh_btn.connect('clicked', lambda b: self._refresh())
        header.append(refresh_btn)
        
        self.append(header)

        scrolled = Gtk.ScrolledWindow()
        scrolled.set_vexpand(True)
        scrolled.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)
        
        self.list_box = Gtk.ListBox()
        self.list_box.set_selection_mode(Gtk.SelectionMode.SINGLE)
        self.list_box.connect('row-activated', self._on_row_activated)
        self.list_box.add_css_class('navigation-sidebar')
        
        scrolled.set_child(self.list_box)
        self.append(scrolled)

    def set_directory(self, path):
        self.current_directory = path
        self.header_label.set_text(os.path.basename(path) or 'Explorer')
        self._refresh()

    def _refresh(self):
        if not self.current_directory:
            return
            
        while True:
            row = self.list_box.get_row_at_index(0)
            if row is None:
                break
            self.list_box.remove(row)

        self._populate_directory(self.current_directory, 0)

    def _populate_directory(self, path, level):
        try:
            entries = sorted(os.listdir(path))
            dirs = [e for e in entries if os.path.isdir(os.path.join(path, e)) and not e.startswith('.')]
            files = [e for e in entries if os.path.isfile(os.path.join(path, e)) and not e.startswith('.')]
            
            for name in dirs:
                self._add_row(name, os.path.join(path, name), True, level)
            
            for name in files:
                self._add_row(name, os.path.join(path, name), False, level)
                
        except PermissionError:
            pass

    def _add_row(self, name, path, is_dir, level):
        row = Gtk.ListBoxRow()
        row.path = path
        row.is_dir = is_dir
        row.expanded = False
        row.level = level
        
        box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        box.set_margin_start(12 + level * 16)
        box.set_margin_end(12)
        box.set_margin_top(4)
        box.set_margin_bottom(4)
        
        if is_dir:
            icon = Gtk.Image.new_from_icon_name('folder-symbolic')
        else:
            ext = os.path.splitext(name)[1].lower()
            icon_name = self._get_file_icon(ext)
            icon = Gtk.Image.new_from_icon_name(icon_name)
        
        box.append(icon)
        
        label = Gtk.Label(label=name)
        label.set_xalign(0)
        label.set_ellipsize(Pango.EllipsizeMode.MIDDLE)
        box.append(label)
        
        row.set_child(box)
        self.list_box.append(row)

    def _get_file_icon(self, ext):
        icon_map = {
            '.py': 'text-x-python-symbolic',
            '.js': 'text-x-javascript-symbolic',
            '.ts': 'text-x-javascript-symbolic',
            '.jsx': 'text-x-javascript-symbolic',
            '.tsx': 'text-x-javascript-symbolic',
            '.json': 'application-x-addon-symbolic',
            '.md': 'text-x-generic-symbolic',
            '.html': 'text-html-symbolic',
            '.htm': 'text-html-symbolic',
            '.css': 'text-css-symbolic',
            '.scss': 'text-css-symbolic',
            '.sass': 'text-css-symbolic',
            '.c': 'text-x-csrc-symbolic',
            '.cpp': 'text-x-c++src-symbolic',
            '.h': 'text-x-chdr-symbolic',
            '.hpp': 'text-x-c++hdr-symbolic',
            '.java': 'text-x-java-symbolic',
            '.rs': 'text-x-generic-symbolic',
            '.go': 'text-x-generic-symbolic',
            '.rb': 'text-x-ruby-symbolic',
            '.php': 'text-x-php-symbolic',
            '.sh': 'text-x-script-symbolic',
            '.bash': 'text-x-script-symbolic',
            '.zsh': 'text-x-script-symbolic',
            '.xml': 'text-xml-symbolic',
            '.yaml': 'text-x-generic-symbolic',
            '.yml': 'text-x-generic-symbolic',
            '.toml': 'text-x-generic-symbolic',
            '.ini': 'text-x-generic-symbolic',
            '.cfg': 'text-x-generic-symbolic',
            '.conf': 'text-x-generic-symbolic',
            '.txt': 'text-x-generic-symbolic',
            '.log': 'text-x-generic-symbolic',
            '.svg': 'image-x-generic-symbolic',
            '.png': 'image-x-generic-symbolic',
            '.jpg': 'image-x-generic-symbolic',
            '.jpeg': 'image-x-generic-symbolic',
            '.gif': 'image-x-generic-symbolic',
            '.ico': 'image-x-generic-symbolic',
            '.pdf': 'x-office-document-symbolic',
            '.doc': 'x-office-document-symbolic',
            '.docx': 'x-office-document-symbolic',
            '.zip': 'package-x-generic-symbolic',
            '.tar': 'package-x-generic-symbolic',
            '.gz': 'package-x-generic-symbolic',
            '.rar': 'package-x-generic-symbolic',
            '.7z': 'package-x-generic-symbolic',
        }
        return icon_map.get(ext, 'text-x-generic-symbolic')

    def _on_row_activated(self, list_box, row):
        if row.is_dir:
            if row.expanded:
                self._collapse_directory(row)
            else:
                self._expand_directory(row)
        else:
            self.emit('file-selected', row.path)

    def _expand_directory(self, row):
        row.expanded = True
        index = row.get_index()
        
        try:
            entries = sorted(os.listdir(row.path))
            dirs = [e for e in entries if os.path.isdir(os.path.join(row.path, e)) and not e.startswith('.')]
            files = [e for e in entries if os.path.isfile(os.path.join(row.path, e)) and not e.startswith('.')]
            
            insert_index = index + 1
            for name in dirs:
                self._insert_row(name, os.path.join(row.path, name), True, row.level + 1, insert_index)
                insert_index += 1
            
            for name in files:
                self._insert_row(name, os.path.join(row.path, name), False, row.level + 1, insert_index)
                insert_index += 1
                
        except PermissionError:
            pass

    def _insert_row(self, name, path, is_dir, level, index):
        row = Gtk.ListBoxRow()
        row.path = path
        row.is_dir = is_dir
        row.expanded = False
        row.level = level
        
        box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        box.set_margin_start(12 + level * 16)
        box.set_margin_end(12)
        box.set_margin_top(4)
        box.set_margin_bottom(4)
        
        if is_dir:
            icon = Gtk.Image.new_from_icon_name('folder-symbolic')
        else:
            ext = os.path.splitext(name)[1].lower()
            icon_name = self._get_file_icon(ext)
            icon = Gtk.Image.new_from_icon_name(icon_name)
        
        box.append(icon)
        
        label = Gtk.Label(label=name)
        label.set_xalign(0)
        label.set_ellipsize(Pango.EllipsizeMode.MIDDLE)
        box.append(label)
        
        row.set_child(box)
        self.list_box.insert(row, index)

    def _collapse_directory(self, row):
        row.expanded = False
        index = row.get_index() + 1
        
        while True:
            child_row = self.list_box.get_row_at_index(index)
            if child_row is None:
                break
            if child_row.level <= row.level:
                break
            self.list_box.remove(child_row)
