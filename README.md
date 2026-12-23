# RegRandomizer

## THIS SOFTWARE WILL HARM YOUR COMPUTER IF YOU RUN IT, MAKE SURE TO USE A VM!
A Windows Registry Randomizer that Randomizes all data inside of Windows Registry Keys.

Basically, I made the software _replica_ of "RegF\*\*\*" in Python. 

How this works is, 
    * For REG_DWORDs - It reads each key's value, adds 1 to it, multiplies with a random integer within range [0,5], then finally subtracts 1 from the final value
    * For REG_BINARY - It generates N number of random hexadecimal numbers from 0x00 to 0xFF [0, 255], for N number of bytes in the original data, then replaces that data with the new random byte sequence
    * FOR REG_SZ - It generates N Number of Random characters, for N number of characters in the original data, then replaces that data with the new random character sequence

Currently targets HKLM/Software, HKLM/System, and all of HKCU.

More destinations and more types (Like REG_EXPAND_SZ) coming soon

KNOWN ISSUES: 
* The UI fully freezes up while the registry replacing is going on
