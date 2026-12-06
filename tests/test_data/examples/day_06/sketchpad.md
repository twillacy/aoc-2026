Non-input, drafting more complex test cases since I still have bugs even though I pass the one example

```
1--2--3--4--5
|  |  |  |  |
6--7--8--9--10
|  |  |  |  |
11-12-13-14-15
|  |  |  |  |
16-17-18-19-20
|  |  |  |  |
21-22-23-24-25
```

And now converting that to the input schema:

(for ease of reference when constructing data sets, read connected points clockwise from top)

```
1-2,6
2-1,7,3
3-2,8,4
4-5,9,3
5-4,10
6-1,7,11
7-2,8,12,6
8-3,9,13,7
10-5,15,9
11-6,12,16
12-7,13,17,11
13-8,14,18,12
14-9,15,19,13
15-10,20,14
16-11,17,21
17-12,18,22,16
18-13,19,23,17
19-14,20,24,18
20-15,25,19
21-16,22
22-17,23,21
23-18,24,22
24-19,25,23
25-20,24
```

The above dataset pasted to `custom-01.txt`.

Revisiting the above to consider distance-from-corner, and compare those results with my solver so far.
```
0--1--2--1--0
|  |  |  |  |
1--2--3--2--1
|  |  |  |  |
2--3--4--3--2
|  |  |  |  |
1--2--3--2--1
|  |  |  |  |
0--1--2--1--0
```

So the distances breakdown should look like:
```
0: 4
1: 8
2: 8
3: 4
4: 1
```