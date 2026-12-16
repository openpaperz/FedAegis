x = 10:10:200;
my = [181.04, 122.27, 100.92, 92.96, 89.26, 87.44, 85.58, 83.87, 82.82, 82.24, 82.53, 81.16, 80.30, 80.06, 78.90, 79.05, 79.21, 78.75, 78.89, 78.11];
krum = [192.265,139.334,119.287,109.274,103.368,98.720,96.223,94.921,93.466,92.276,92.501,92.801,93.337,92.060,92.652,92.700,91.898,91.018,90.868,90.975];
user = [1893.017,1348.625,980.801,766.853,609.551,484.163,376.187,297.293,242.454,197.004,173.468,157.349,141.259,128.993,118.971,111.120,104.926,99.782,95.732,93.905];
avg = [192.237,139.870,117.572,106.290,99.868,95.934,92.385,91.075,89.702,87.804,87.598,87.409,86.084,85.821,85.514,84.434,83.782,83.733,82.578,82.485];
dp = [2706.292,2706.132,2710.567,2710.368,2702.759,2709.456,2708.347,2715.488,2709.760,2699.439,2696.736,2709.940,2721.007,2695.427,2712.852,2702.511,2712.090,2700.154,2704.425,2714.836];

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
legend([h_my, h_krum, h_user, h_avg, h_dp], 'Location', 'northwest', 'FontWeight', 'bold');

set(gca, 'FontSize', 30, 'Fontname', 'Times New Roman', 'FontWeight', 'bold');

xlabel('Number of Training Rounds', 'FontWeight', 'bold');
yyaxis left;
ylabel('Training Loss', 'FontWeight', 'bold');
xlim([22, 205]); % Set the axis limits.
xticks(25:25:205); % Set the tick positions.
ylim([70, 190]); % Set the axis limits.
yticks(60:20:190); % Set the tick positions.
ax = gca;
ax.YAxis(1).Color = 'k';

yyaxis right;
ylabel('Training Loss (DP-BREM)', 'FontWeight', 'bold');
ylim([2690, 2730]);
yticks(2690:10:2730);
ax = gca;
ax.YAxis(2).Color = dpc;

%set(gcf, 'PaperPosition', );%Set the figure position.
%set(gcf, 'PaperSize', [15 15])
exportgraphics(gcf, './image/ct_base_train_loss.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');
hold off;
