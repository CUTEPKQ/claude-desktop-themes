import { expect, test } from 'claude-code/testing'

// Filled in by discover.sh. Starts a session, then runs each command the mod registered
// with no arguments and with "list", and prints what the mod set and said.
test('discover', async ($, on) => {
__STUBS__
  const replies: any[] = []
  for (const c of [...state.commands]) {
    for (const args of ['', 'list', 'help']) {
      try { const r: any = await $.command.run({ command: c.name, args } as never); replies.push({ command: c.name, args, text: r?.text ?? null }) }
      catch (err) { replies.push({ command: c.name, args, error: String(err).slice(0, 200) }) }
    }
  }
  console.log('@@DISCOVER@@' + JSON.stringify({ commands: state.commands, sets: state.sets, texts: state.texts, replies }) + '@@END@@')
  expect(true).toBe(true)
})
