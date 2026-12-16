""" Some crypto utils based on petlib """

####################################################################
# imports
####################################################################
from hashlib 		import sha256
from binascii 		import hexlify, unhexlify
import struct


def float_to_int(f):
  ''' Convert float to int based on its bit representation. '''
  return struct.unpack('<I', struct.pack('<f', f))[0]
def int_to_float(i):
  return struct.unpack('<f', struct.pack('<I', i))[0]

def double_to_int(f):
	return struct.unpack('<Q', struct.pack('<d', f))[0]
def int_to_double(i):
  return struct.unpack('<d', struct.pack('<Q', i))[0]


if __name__ == '__main__':
  f = 0.77
  # print(type(f), float_to_int(f))
  # print(double_to_int(f))
  i = float_to_int(f)
  print(i, hex(i))
  x = int_to_float(i)
  print(int_to_float(float_to_int(f)))
  print(int_to_double(double_to_int(f)))

