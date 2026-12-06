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