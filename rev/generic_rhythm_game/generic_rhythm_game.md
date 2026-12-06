We are given 3 javascript files:
- notes.js
- game.min.js
- flag.js

`notes.js` and `flag.js` are just used to declare global variables, so the main logic lies in `game.min.js`.

It is a one-liner file, so we can use a tool like https://beautifier.io/ to make it more readable.

Searching for references of `FLAG_INIT`, we see it here:
```javascript
const N = FLAG_INIT[_0xce5a01(0x186)],
    L = new Uint8Array(N * N),
    U = new Uint8Array(N * N);
let state = FLAG_INIT[_0xce5a01(0x177)](),
    pendingEv = [];
```

Let's look at what `_0xce5a01` does:

Tracing where it comes from, it is used to reference a list of symbols:
```javascript
const _0x1d7c42 = ['gain', '581868WaYNEN', '303ZsBvZw', 'push', ...]
```

The input to `_0xce5a01` is subtracted by 0x13b to get the index of the symbol.

I renamed everything to `get_symbol_1`, so I can one shot make a python script to search for all instances of `get_symbol_1(x)`, and replace it with the corresponding string.
```python
symbols = ['gain', '581868WaYNEN', '303ZsBvZw', 'push', ...]
contents = open("edited.game.min.js", "r").read()
outfile = open("edited1.game.min.js", "w")
idx = 0
search = "get_symbol_1("
while idx < len(contents):
    # end
    if idx + len(search) >= len(contents):
        outfile.write(contents[idx:])
        break
    elif contents[idx:idx+len(search)] == search:
        # get end index
        end_idx = idx + len(search)
        while contents[end_idx] != ")":
            end_idx += 1
        # get input arg
        arg = int(contents[idx+len(search):end_idx], 16)

        # resolve symbol
        symbol = "'" + symbols[arg-0x13b] + "'"
        outfile.write(symbol)
        idx = end_idx + 1
    else:
        outfile.write(contents[idx])
        idx += 1

outfile.close()
```

After resolving it, we can see the main functionality:
```js
function loop() {
    const get_symbol_1 = get_symbol_1;
    if (songStart === null) ctx['fillStyle'] = '#111', ctx['fillRect'](0x0, 0x0, W, H), ctx['fillStyle'] = '#eee', ctx['textAlign'] = 'center', ctx['font'] = '24px sans-serif', ctx['fillText'](ready ? 'Press\x20SPACE\x20to\x20start' : 'Loading…', W / 0x2, H / 0x2);
    else {
        const _0x3c9bb6 = now();
        update(_0x3c9bb6), flushEvents(bin(_0x3c9bb6)), draw(_0x3c9bb6);
        if (_0x3c9bb6 >= songEnd) {
            flushEvents(Infinity);
            const _0x3e3b97 = perfect === notes['length'];
            flagText = _0x3e3b97 ? String['fromCharCode'](...state) : '';
            if (_0x3e3b97) console['log'](flagText);
            ctx['fillStyle'] = 'rgba(0,0,0,0.7)', ctx['fillRect'](0x0, 0x0, W, H), ctx['fillStyle'] = '#fff', ctx['textAlign'] = 'center', ctx['font'] = '28px sans-serif', ctx['fillText']('' ['concat'](perfect, '/')['concat'](notes['length']), W / 0x2, H / 0x2 - 0x14), ctx['font'] = '18px monospace', ctx['fillStyle'] = _0x3e3b97 ? '#6f6' : '#f66', ctx['fillText'](_0x3e3b97 ? flagText['replace'](/[^\x20-\x7e]/g, '?') : 'Please play a perfect game to get a flag!', W / 0x2, H / 0x2 + 0x14);
            return;
        }
    }
    requestAnimationFrame(loop);
}
```

In particular, the program checks if the user has all perfect, and gets the flag from `state`.

Let's see where `state` is referenced:

We see some calculation being done here:
```javascript
const N = FLAG_INIT['length'],
    L = new Uint8Array(N * N),
    U = new Uint8Array(N * N);
let state = FLAG_INIT['slice'](),
    pendingEv = [];

function applyEvent([_0x11b288, _0x379753, _0xca4886]) {
    const get_symbol_1 = get_symbol_1,
        _0x115da8 = mulberry32((_0x11b288 * 0x2 + _0x379753) * 0x20 + _0xca4886 >>> 0x0);
    for (let i1 = 0x0; i1 < N; i1++)
        for (let j1 = 0x0; j1 < N; j1++)
            if (i1 !== j1)(i1 > j1 ? L : U)[i1 * N + j1] = _0x115da8() >>> 0x18;
    const _0x58c89b = state['map']((_0x287969, row_idx1) => {
        let U_sum = state[row_idx1];
        for (let col_idx1 = row_idx1 + 0x1; col_idx1 < N; col_idx1++) U_sum += U[row_idx1 * N + col_idx1] * state[col_idx1];
        return U_sum & 0xff;
    });
    state = _0x58c89b['map']((_0x5aca09, row_idx2) => {
        let L_sum = _0x58c89b[row_idx2];
        for (let col_idx2 = 0x0; col_idx2 < row_idx2; col_idx2++) L_sum += L[row_idx2 * N + col_idx2] * _0x58c89b[col_idx2];
        return L_sum & 0xff;
    });
}
```

Next we need to see where `applyEvent` is called:
```javascript
function flushEvents(_0x50d958) {
    const get_symbol_1 = get_symbol_1,
        _0x2082e2 = pendingEv['filter'](_0x42681c => _0x42681c[0x0] < _0x50d958)['sort']((_0x5c20fc, _0x364106) => _0x5c20fc[0x0] - _0x364106[0x0] || _0x5c20fc[0x1] - _0x364106[0x1] || _0x5c20fc[0x2] - _0x364106[0x2]);
    pendingEv = pendingEv['filter'](_0x31d8cf => _0x31d8cf[0x0] >= _0x50d958), _0x2082e2['forEach'](applyEvent);
}
```

Looks like it is sorting tuples of 3 (same structure as `NOTES`), then calling `applyEvent` on each note.

Each note has 4 attributes:
- `k`: Lane
- `p`: Pitch
- `s`: Start
- `e`: End

Each event has 3 values:
- Current time (multiplied by 10 then rounded to nearest integer `bin = _0x2359e3 => Math['round'](_0x2359e3 * 0xa)`)
- Event type (1 for keydown, 0 for keyup)
- Key index (lane)

To apply all events, we need to refer use 2 events:
- `s` attribute with keydown type and `k` for lane
- `e` attribute with keyup type and `k` for lane

Then sort them in order of time and apply them to `state`. (If same time and event type, then sort by `k`)

Flag: `bctf{i_Ju5t_r3Al1Y_L1kE_Th1S_50Ng}`

Python script: [solve.py](./solve.py)

Javascript:
```javascript
function solve() {
    let arr = [];

    for (let i = 0; i < NOTES.length; i++) {
        let note = NOTES[i];
        arr.push([bin(note[2]), 1, note[0]]); // keydown at start time
        arr.push([bin(note[3]), 0, note[0]]); // keyup at end time
    }
    arr['sort']((_0x5c20fc, _0x364106) => _0x5c20fc[0x0] - _0x364106[0x0] || _0x5c20fc[0x1] - _0x364106[0x1] || _0x5c20fc[0x2] - _0x364106[0x2]);

    arr.forEach(applyEvent);

    console.log(arr[0]);
    console.log(arr[1]);

    console.log(String.fromCharCode(...state));
}
```