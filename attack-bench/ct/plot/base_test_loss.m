x = 10:10:200;
my = [184.70, 123.04, 101.51, 92.41, 87.92, 85.45, 83.70, 82.14, 81.02, 79.95, 79.19, 78.45, 77.87, 77.62, 77.18, 76.69, 76.46, 76.20, 76.07, 75.54];
krum = [196.218,139.347,119.608,109.605,103.228,99.161,96.875,95.047,93.149,92.695,92.369,93.031,94.001,92.850,92.553,93.060,92.958,92.302,91.989,92.527];
user = [1905.178,1362.127,992.630,779.734,622.168,493.403,385.892,302.819,248.586,203.065,176.788,158.980,143.601,131.029,119.809,111.846,105.604,100.574,96.856,94.914];
avg = [196.213,140.434,118.275,106.464,99.847,96.096,92.849,90.710,89.559,88.310,87.813,87.153,86.586,86.459,85.505,84.635,84.139,83.973,83.388,83.250];
dp = [2717.046,2717.588,2716.530,2716.035,2716.346,2717.142,2716.414,2717.822,2715.794,2714.368,2713.695,2715.010,2714.639,2713.937,2713.779,2713.367,2714.140,2712.647,2713.319,2715.402];


colors = [
0  114  189;
237  177   32;
119  172   48;
217   83   25;
77   77   77;];
colors = colors/255;
mc = colors(4, :); % myagg
kc = colors(3, :); % krum
uc = colors(2, :); % udp
ac = colors(1, :); % avg
dpc = colors(5, :); % dp-brem

% mc = [62, 107, 7] / 255;
% kc = [237, 177, 32] / 255;
% uc = [126, 47, 142] / 255;
% ac = [217, 83, 25] / 255;
% Create a new figure.
% figure;

% Set the figure aspect ratio, for example 16:9.
desiredAspectRatio = 7.1/6; %7.7/6;
width = 7; % Set the figure width.
height = width / desiredAspectRatio; % Calculate the height from the aspect ratio.
set(gcf, 'Position', [100, 100, width * 100, height * 100]); % Set the figure window position and size.

% Plot the lines, set their colors, styles, and widths, and add labels.
yyaxis left;
plot(x, my, '-', 'Marker', '^', 'Color', mc, 'LineWidth', 1.5, 'DisplayName', 'FedAegis');
hold on; % Keep the current plot to add more lines.

plot(x, krum, '-.', 'Marker', 'v', 'Color', kc, 'LineWidth', 1.5, 'DisplayName', 'Multi-Krum');
plot(x, user, ':', 'Marker', 'o', 'Color', uc, 'LineWidth', 1.5, 'DisplayName', 'UDP-FL');
plot(x, avg, '--', 'Marker', 's', 'Color', ac, 'LineWidth', 1.5, 'DisplayName', 'FedAvg');

yyaxis right;
h_dp = plot(x, dp, '-', 'Marker', 'd', 'Color', dpc, 'LineWidth', 1.5, 'DisplayName', 'DP-BREM');

yyaxis left;
h_my = findobj(gca, 'DisplayName', 'FedAegis');
h_krum = findobj(gca, 'DisplayName', 'Multi-Krum');
h_user = findobj(gca, 'DisplayName', 'UDP-FL');
h_avg = findobj(gca, 'DisplayName', 'FedAvg');
lgd = legend([h_my, h_krum, h_user, h_avg, h_dp], 'FontWeight', 'bold');
set(lgd, 'Position', [0.23, 0.67, 0.2, 0.2]); % [left, bottom, width, height], adjust as needed

set(gca, 'FontSize', 30, 'Fontname', 'Times New Roman', 'FontWeight', 'bold');

xlabel('Number of Training Rounds', 'FontWeight', 'bold');
yyaxis left;
ylabel('Test Loss', 'FontWeight', 'bold');
xlim([10, 205]); % Set the axis limits.
xticks(25:25:205); % Set the tick positions.
ylim([70, 190]); % Set the axis limits.
yticks(60:20:180); % Set the tick positions.
ax = gca;
ax.YAxis(1).Color = 'k';

yyaxis right;
ylabel('Test Loss (DP-BREM)', 'FontWeight', 'bold');
ylim([2710, 2730]);
yticks(2710:5:2730);
ax = gca;
ax.YAxis(2).Color = dpc;

%set(gcf, 'PaperPosition', );%Set the figure position.
%set(gcf, 'PaperSize', [15 15])
exportgraphics(gcf, './image/ct_base_test_loss.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');
hold off;
