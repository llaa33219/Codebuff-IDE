pkgdatadir = get_option('prefix') / get_option('datadir') / meson.project_name()
moduledir = pkgdatadir / 'codebuff_ide'

python_sources = [
  '__init__.py',
  'main.py',
  'application.py',
  'window.py',
  'sidebar.py',
  'editor.py',
  'terminal_panel.py',
  'chat_panel.py',
  'file_browser.py',
  'preferences.py',
]

install_data(python_sources, install_dir: moduledir)

gnome = import('gnome')

gnome.compile_resources('codebuff-ide',
  'codebuff-ide.gresource.xml',
  gresource_bundle: true,
  install: true,
  install_dir: pkgdatadir,
)

configure_file(
  input: 'codebuff-ide.in',
  output: 'codebuff-ide',
  configuration: conf,
  install: true,
  install_dir: get_option('bindir'),
  install_mode: 'rwxr-xr-x'
)
