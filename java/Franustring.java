public final class Franustring {
    // franustring builds the untruncated stream (whole digits and whole
    // "(N)" markers) and slices to n. Position p is always len+1, so no
    // separate counter is needed.
    static String franustring(int n) {
        StringBuilder s = new StringBuilder();
        while (s.length() < n) {
            int p = s.length() + 1;
            if ((p + 1) % 10 == 0) {
                s.append('(').append(p + 1).append(')');
            } else {
                s.append(p % 10);
            }
        }
        return s.substring(0, n);
    }

    public static void main(String[] args) {
        int n = -1;
        try {
            n = Integer.parseInt(args[0]);
        } catch (ArrayIndexOutOfBoundsException | NumberFormatException e) {
            // fall through to the usage check below
        }
        if (n < 0) {
            System.err.println("usage: franustring <non-negative int>");
            System.exit(1);
        }
        System.out.println(franustring(n));
    }
}
