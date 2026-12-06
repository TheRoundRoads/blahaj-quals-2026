    if ( input_buf[1]
        + input_buf[0]
        + input_buf[7]
        + input_buf[4]
        - input_buf[2]
        - input_buf[3]
        - input_buf[5]
        + input_buf[6] != 121 )
        return failed;
    if ( input_buf[2]
        + input_buf[3]
        + input_buf[1]
        + input_buf[4]
        - input_buf[0]
        - input_buf[7]
        - input_buf[5]
        + input_buf[6] != 113 )
        return failed;
    if ( input_buf[5]
        + input_buf[1]
        + input_buf[0]
        + input_buf[2]
        - input_buf[6]
        - input_buf[4]
        - input_buf[3]
        + input_buf[7] != 93 )
        return failed;
    if ( input_buf[2]
        + input_buf[1]
        + input_buf[6]
        + input_buf[1]
        + input_buf[3]
        - input_buf[4]
        - input_buf[7]
        - input_buf[0]
        + input_buf[5] == 158 )
        return qword_55555555A290;
    return failed;
    }

    __int64 sub_555555556E28()
    {
    if ( input_buf[0]
        + input_buf[2]
        + input_buf[5]
        + input_buf[6]
        - input_buf[3]
        - input_buf[1]
        - input_buf[4]
        + input_buf[7] != 97 )
        return failed;
    if ( input_buf[6]
        + input_buf[7]
        + input_buf[2]
        + input_buf[3]
        - input_buf[5]
        - input_buf[1]
        - input_buf[0]
        + input_buf[4] != 105 )
        return failed;
    if ( input_buf[4]
        + input_buf[5]
        + input_buf[3]
        + input_buf[2]
        - input_buf[7]
        - input_buf[0]
        - input_buf[6]
        + input_buf[1] != 97 )
        return failed;
    if ( input_buf[6]
        + input_buf[5]
        + input_buf[3]
        + input_buf[2]
        - input_buf[7]
        - input_buf[1]
        - input_buf[4]
        + input_buf[0] == 101 )
        return qword_55555555A280[0];
    return failed;
    }
