import { expect, test } from 'claude-code/testing'

// Filled in by capture.sh. Starts a session, applies the theme the way a user would,
// records the theme.set call, then draws the Backdrop render site for the desktop app.
test('capture', async ($, on) => {
__STUBS__
  let reply: unknown = null
  if ('__CMD__') {
    try { reply = await $.command.run({ command: '__CMD__', args: '__ARGS__' } as never) } catch (err) { reply = { text: String(err) } }
  }
  const last: any = state.sets.at(-1) ?? {}
  const scene = last?.backdrop?.scene ?? last?.backdrop?.id ?? '__SCENE__'
  const ui = await $.ui.mount({
    plugin: '__PLUGIN__', component: 'Backdrop', surface: 'desktop', requestId: 'capture',
    viewport: { columns: 160, rows: 50 },
    props: { plugin: '__PLUGIN__', scene, id: scene, glass: last?.backdrop?.glass, overrideColorScheme: '__SCHEME__' || last?.overrideColorScheme },
  } as never)
  const svg: any = await ui.find({ type: 'Svg' } as never)
  console.log('@@CAPTURE@@' + JSON.stringify({ scene, sets: state.sets, reply, svg: svg?.props?.source ?? null }) + '@@END@@')
  expect(svg).toBeDefined()
})
