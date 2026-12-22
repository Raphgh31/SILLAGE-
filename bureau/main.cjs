const {app, BrowserWindow, Menu, session} = require('electron')
const path = require('node:path')
const fs = require('node:fs')

app.enableSandbox()
app.setAppUserModelId('fr.sillage.vallee')
let fenetre
if (!app.requestSingleInstanceLock()) app.quit()
else {
  app.on('second-instance', () => {
    if (!fenetre || fenetre.isDestroyed()) return
    if (fenetre.isMinimized()) fenetre.restore()
    fenetre.focus()
  })
  app.on('window-all-closed', () => app.quit())
  app.whenReady().then(async () => {
    Menu.setApplicationMenu(null)
    const profil = path.join(app.getPath('userData'), 'affichage.json')
    let plein = false
    try { plein = JSON.parse(fs.readFileSync(profil, 'utf8')).plein === true } catch {}
    const local = session.defaultSession
    local.setPermissionRequestHandler((_, permission, repondre) => repondre(permission === 'fullscreen'))
    local.webRequest.onBeforeRequest({urls:['http://*/*','https://*/*','ws://*/*','wss://*/*']},
      (_, repondre) => repondre({cancel:true}))
    fenetre = new BrowserWindow({
      width:1280, height:720, useContentSize:true, backgroundColor:'#0c0e17',
      title:'Sillage', show:false, fullscreen:plein,
      webPreferences:{sandbox:true, contextIsolation:true, nodeIntegration:false, webviewTag:false}
    })
    const page = fenetre.webContents
    fenetre.on('page-title-updated', e => e.preventDefault())
    page.setWindowOpenHandler(() => ({action:'deny'}))
    page.on('will-navigate', e => e.preventDefault())
    page.on('before-input-event', (e,touche) => {
      if (touche.type !== 'keyDown' || touche.isAutoRepeat) return
      if (touche.key === 'F11' || (touche.alt && touche.key === 'Enter')) {
        e.preventDefault()
        fenetre.setFullScreen(!fenetre.isFullScreen())
      } else if (touche.key === 'Escape' && fenetre.isFullScreen()) {
        fenetre.setFullScreen(false)
      }
    })
    fenetre.on('close', () => {
      try { fs.writeFileSync(profil, JSON.stringify({plein:fenetre.isFullScreen()})) }
      catch (err) { console.warn(err.message) }
    })
    await fenetre.loadFile(path.join(__dirname,'index.html'),{query:{vallee:'',vue:'B'}})
    fenetre.show()
  }).catch(err => {console.error(err); app.exit(1)})
}
