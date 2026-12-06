symbols = ['gain', '581868WaYNEN', '303ZsBvZw', 'push', 'lane', 'held', 'currentTime', '28px\x20sans-serif', '#6f6', 'buffer', 'decodeAudioData', 'text', 'Space', 'width', 'splice', '645856gcfmMO', 'forEach', '3ohNIwR', 'add', 'font', '\x20\x20\x20Miss:\x20', 'fillStyle', 'has', 'log', '10070DEkVmT', 'acoustic_grand_piano', 'textAlign', '#888', '3133229umUopx', 'fillText', 'center', '18px\x20monospace', 'replace', '#7cf', 'keydown', '#f66', '4658ymaBdv', 'bold\x2016px\x20sans-serif', 'state', 'then', '16px\x20sans-serif', 'start', 'repeat', '#1c1c1c', 'slice', '954645StidlW', 'value', '502224guPtJg', 'createBufferSource', 'Perfect:\x20', 'find', 'pending', '56JkKmIt', '#fff', 'indexOf', 'PERFECT', 'concat', 'perfect', 'filter', 'length', 'accomp.mp3', 'left', 'instrument', '6pSpJSL', 'globalAlpha', 'resume', 'keyup', 'toUpperCase', 'toLowerCase', 'all', '1791vxtsFH', 'destination', 'stop', 'duration', 'height', '24px\x20sans-serif', '#4a8', '#2a2a3a', 'Please\x20play\x20a\x20perfect\x20game\x20to\x20get\x20a\x20flag!', 'fillRect', 'key', 'connect', 'arrayBuffer', '#181818', 'delete', 'max', 'map', 'miss', 'getContext', 'sort']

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

        # resolve symbol (for some reason its subtract 0x14b instead)
        symbol = "'" + symbols[arg-0x14b] + "'"

        outfile.write(symbol)
        idx = end_idx + 1

    else:
        outfile.write(contents[idx])
        idx += 1


outfile.close()