project('codebuff-ide',
  version: '0.1.0',
  meson_version: '>= 0.59.0',
)

gnome = import('gnome')
i18n = import('i18n')
python = import('python')

python_installation = python.find_installation('python3')
python_dir = python_installation.get_install_dir()

pkgdatadir = get_option('prefix') / get_option('datadir') / meson.project_name()
moduledir = pkgdatadir / 'codebuff_ide'

conf = configuration_data()
conf.set('PYTHON', python_installation.full_path())
conf.set('VERSION', meson.project_version())
conf.set('localedir', get_option('prefix') / get_option('localedir'))
conf.set('pkgdatadir', pkgdatadir)
conf.set('APPLICATION_ID', 'net.bloupla.codebuffide')

subdir('data')
subdir('src')

gnome.post_install(
  glib_compile_schemas: true,
  gtk_update_icon_cache: true,
  update_desktop_database: true,
)
